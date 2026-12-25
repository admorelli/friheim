//! Friheim gateway client module (staging, compile-checked standalone).
//!
//! Drop-in shape for friheim-client `net.rs`: wraps a TcpStream in
//! rustls with SPKI/certificate pinning, sends the AUTH frame, then
//! exposes Read+Write so packet code is unchanged. The game password
//! never reaches this code; only the single-use launcher token does.

use std::io::{self, Read, Write};
use std::net::TcpStream;
use std::sync::Arc;

use rustls::client::danger::{HandshakeSignatureValid, ServerCertVerified, ServerCertVerifier};
use rustls::pki_types::{CertificateDer, ServerName, UnixTime};
use rustls::{ClientConfig, ClientConnection, DigitallySignedStruct, Error, SignatureScheme, StreamOwned};
use sha2::{Digest, Sha256};

/// Verifier that trusts exactly the pinned certificate SHA-256 hashes
/// (current + next during rotation), delivered via the signed patch
/// manifest. No CA, no hostname trust, no downgrade.
#[derive(Debug)]
struct PinVerifier {
    pins: Vec<[u8; 32]>,
}

impl ServerCertVerifier for PinVerifier {
    fn verify_server_cert(
        &self,
        end_entity: &CertificateDer<'_>,
        _intermediates: &[CertificateDer<'_>],
        _server_name: &ServerName<'_>,
        _ocsp: &[u8],
        _now: UnixTime,
    ) -> Result<ServerCertVerified, Error> {
        let hash: [u8; 32] = Sha256::digest(end_entity.as_ref()).into();
        if self.pins.contains(&hash) {
            Ok(ServerCertVerified::assertion())
        } else {
            Err(Error::InvalidCertificate(
                rustls::CertificateError::UnknownIssuer,
            ))
        }
    }

    fn verify_tls12_signature(
        &self,
        _message: &[u8],
        _cert: &CertificateDer<'_>,
        _dss: &DigitallySignedStruct,
    ) -> Result<HandshakeSignatureValid, Error> {
        Err(Error::PeerIncompatible(rustls::PeerIncompatible::Tls12NotOffered))
    }

    fn verify_tls13_signature(
        &self,
        message: &[u8],
        cert: &CertificateDer<'_>,
        dss: &DigitallySignedStruct,
    ) -> Result<HandshakeSignatureValid, Error> {
        rustls::crypto::verify_tls13_signature(
            message,
            cert,
            dss,
            &rustls::crypto::ring::default_provider().signature_verification_algorithms,
        )
    }

    fn supported_verify_schemes(&self) -> Vec<SignatureScheme> {
        rustls::crypto::ring::default_provider()
            .signature_verification_algorithms
            .supported_schemes()
    }
}

pub type GatewayStream = StreamOwned<ClientConnection, TcpStream>;

/// Player-facing gateway endpoints. These are the only game addresses
/// the launcher/client config carries; realm backend hosts and ports
/// stay gateway-only and are never advertised to the client.
#[derive(Debug, Clone)]
pub struct GatewayEndpoints {
    pub login: String,
    pub char: String,
    pub map: String,
}

impl GatewayEndpoints {
    pub fn address(&self, channel: &str) -> io::Result<&str> {
        match channel {
            "login" => Ok(&self.login),
            "char" => Ok(&self.char),
            "map" => Ok(&self.map),
            _ => Err(io::Error::new(
                io::ErrorKind::InvalidInput,
                "bad gateway channel",
            )),
        }
    }
}

/// Connect to a channel gateway port, authenticate the selected realm,
/// return the spliced stream plus the route ticket (login only). The
/// port supplies login/char/map, so the AUTH frame carries only realm
/// and credential inside TLS. Char/map reuse the route ticket and
/// ignore advertised backend addresses.
pub fn connect_gateway(
    addr: &str,
    server_name: &str,
    pins_hex: &[&str],
    realm: &str,
    channel: &str,
    credential: &str,
) -> io::Result<(GatewayStream, Option<String>)> {
    if realm.is_empty()
        || !realm
            .bytes()
            .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || b == b'-')
        || !matches!(channel, "login" | "char" | "map")
    {
        return Err(io::Error::new(
            io::ErrorKind::InvalidInput,
            "bad gateway realm or channel",
        ));
    }
    let pins = pins_hex
        .iter()
        .map(|h| {
            let bytes = (0..h.len())
                .step_by(2)
                .map(|i| u8::from_str_radix(&h[i..i + 2], 16))
                .collect::<Result<Vec<u8>, _>>()
                .map_err(|_| io::Error::new(io::ErrorKind::InvalidInput, "bad pin hex"))?;
            <[u8; 32]>::try_from(bytes.as_slice())
                .map_err(|_| io::Error::new(io::ErrorKind::InvalidInput, "pin must be 32 bytes"))
        })
        .collect::<io::Result<Vec<_>>>()?;

    let mut config = ClientConfig::builder()
        .dangerous()
        .with_custom_certificate_verifier(Arc::new(PinVerifier { pins }))
        .with_no_client_auth();
    config.alpn_protocols = vec![b"friheim-gw/1".to_vec()];

    let name = ServerName::try_from(server_name.to_owned())
        .map_err(|_| io::Error::new(io::ErrorKind::InvalidInput, "bad server name"))?;
    let conn = ClientConnection::new(Arc::new(config), name)
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidInput, e))?;
    let sock = TcpStream::connect(addr)?;
    let mut stream = StreamOwned::new(conn, sock);

    stream.write_all(format!("AUTH {realm} {credential}\n").as_bytes())?;
    let mut line = Vec::new();
    let mut byte = [0u8; 1];
    while !line.ends_with(b"\n") && line.len() < 512 {
        if stream.read(&mut byte)? == 0 {
            break;
        }
        line.push(byte[0]);
    }
    let reply = String::from_utf8_lossy(&line).trim().to_owned();
    if let Some(ticket) = reply.strip_prefix("OK ") {
        Ok((stream, Some(ticket.to_owned())))
    } else if reply == "OK" {
        Ok((stream, None))
    } else {
        Err(io::Error::new(
            io::ErrorKind::PermissionDenied,
            format!("gateway rejected auth: {reply}"),
        ))
    }
}

fn main() {
    // Smoke entry: FRIHEIM_GW_LOGIN_ADDR, FRIHEIM_GW_PIN,
    // FRIHEIM_GW_TOKEN, FRIHEIM_GW_REALM (pure|swift|storm).
    let addr = std::env::var("FRIHEIM_GW_LOGIN_ADDR")
        .unwrap_or_else(|_| "127.0.0.1:16901".into());
    let pin = std::env::var("FRIHEIM_GW_PIN").expect("FRIHEIM_GW_PIN");
    let token = std::env::var("FRIHEIM_GW_TOKEN").expect("FRIHEIM_GW_TOKEN");
    let realm = std::env::var("FRIHEIM_GW_REALM").unwrap_or_else(|_| "pure".into());
    let (mut stream, ticket) =
        connect_gateway(&addr, "gateway.friheim.invalid", &[&pin], &realm, "login", &token)
            .expect("gateway login");
    println!("gateway login OK, ticket issued: {}", ticket.is_some());
    // Send a harmless probe packet; rAthena will drop/close on garbage,
    // which still proves the splice reached the real login server.
    let _ = stream.write_all(b"\x64\x00\x00\x00");
    let mut buf = [0u8; 64];
    match stream.read(&mut buf) {
        Ok(n) => println!("backend replied {n} bytes"),
        Err(e) => println!("backend closed after probe: {e}"),
    }
}
