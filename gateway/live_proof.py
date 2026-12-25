import json, socket, ssl, struct, time, urllib.request, http.cookiejar, secrets, hashlib, base64, re, pathlib
API="http://127.0.0.1:18773"
user="gw"+str(int(time.time()))[-8:]
pw=secrets.token_urlsafe(18)
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def post(path, body, headers=None):
    req=urllib.request.Request(API+path, data=json.dumps(body).encode(),
        headers={"Content-Type":"application/json","X-Friheim-Panel":"1",**(headers or {})}, method="POST")
    with op.open(req, timeout=10) as r:
        return r.status, json.loads(r.read() or b"{}")
st,_=post("/api/register",{"username":user,"email":user+"@example.invalid","password":pw,"sex":"M","acceptRules":True,"website":"","elapsedMs":6000})
print("register",st,user)
pem=(pathlib.Path.home()/"work/ro-vanilla/gateway/.local/cert.pem").read_text()
pin=hashlib.sha256(base64.b64decode(re.sub(r"-----[^-]+-----|\s","",pem))).hexdigest()
def gw(port, realm, cred):
    ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
    ctx.minimum_version=ssl.TLSVersion.TLSv1_3; ctx.maximum_version=ssl.TLSVersion.TLSv1_3
    ctx.set_alpn_protocols(["friheim-gw/1"])
    raw=socket.create_connection(("127.0.0.1",port),timeout=10)
    c=ctx.wrap_socket(raw,server_hostname="gateway.friheim.invalid")
    der=c.getpeercert(binary_form=True)
    assert hashlib.sha256(der).hexdigest()==pin, "pin mismatch"
    assert c.version()=="TLSv1.3" and c.selected_alpn_protocol()=="friheim-gw/1"
    c.sendall(f"AUTH {realm} {cred}\n".encode())
    line=b""
    while not line.endswith(b"\n"):
        chunk=c.recv(1)
        assert chunk, "gateway closed"
        line+=chunk
    parts=line.decode().strip().split(" ")
    assert parts[0]=="OK", line
    return c, (parts[1] if len(parts)>1 else None)
def recvn(c,n):
    data=b""
    while len(data)<n:
        chunk=c.recv(n-len(data))
        assert chunk, f"closed at {len(data)}/{n}"
        data+=chunk
    return data
def read_avail(c, wait=3.0):
    c.settimeout(wait); data=b""
    try:
        while True:
            chunk=c.recv(65536)
            if not chunk: break
            data+=chunk
            if len(data)>200: break
    except (socket.timeout, ssl.SSLWantReadError):
        pass
    c.settimeout(10)
    return data
for realm in ["pure","swift","storm"]:
    st,body=post("/api/auth/game-ticket",{"realm":realm})
    ticket=body["ticket"]
    c,route=gw(16901,realm,ticket)
    assert route
    # replay same game ticket through gateway must fail (claim once)
    try:
        gw(16901,realm,ticket); raise SystemExit("replay accepted!")
    except AssertionError as e:
        assert "OK" not in str(e)
    # SSO login packet 0x0825
    pkt=struct.pack("<HHI",0x0825,92+len(ticket),20250402)+bytes([0])
    pkt+=user.encode().ljust(24,b"\0")+b"\0"*27+b"\0"*17+b"\0"*15+ticket.encode()
    c.sendall(pkt)
    head=recvn(c,4); pid,length=struct.unpack("<HH",head)
    assert pid==0x0AC4, hex(pid)
    rest=recvn(c,length-4); body_pkt=head+rest
    login1,acct,login2=struct.unpack_from("<III",body_pkt,4)
    sex=body_pkt[46]
    adv_ip=".".join(str(b) for b in body_pkt[64:68]); adv_port=struct.unpack_from("<H",body_pkt,68)[0]
    print(realm,"login OK acct",acct,"advertised char",adv_ip,adv_port,"(ignored)")
    c.close()
    # char via gateway 16902
    c,_=gw(16902,realm,route)
    c.sendall(struct.pack("<HIII",0x0065,acct,login1,login2)+bytes([0,0,sex]))
    data=read_avail(c)
    assert len(data)>=4 and struct.unpack_from("<I",data,0)[0]==acct, data[:16].hex()
    print(realm,"char OK bytes",len(data),"first packets",data[4:6].hex())
    # create character if list empty-ish: try make char slot0
    name=("Gw"+realm[:2]+user[-6:])[:23]
    mk=struct.pack("<H",0x0A39)+name.encode().ljust(24,b"\0")+bytes([0])+struct.pack("<HHI",1,1,0)+bytes([sex])
    c.sendall(mk)
    data2=read_avail(c)
    print(realm,"makechar reply bytes",len(data2),data2[:2].hex())
    # select slot 0
    c.sendall(struct.pack("<HB",0x0066,0))
    data3=read_avail(c,5)
    ids=[hex(struct.unpack_from("<H",data3,i)[0]) for i in range(0,min(len(data3),40),2)]
    print(realm,"select reply bytes",len(data3),"head",data3[:8].hex())
    char_id=None
    # HC_NOTIFY_ZONESVR 0x0AC5: id,len,char_id,mapname[16],ip,port...
    idx=data3.find(struct.pack("<H",0x0AC5))
    if idx>=0:
        char_id=struct.unpack_from("<I",data3,idx+2)[0]
    print(realm,"zone char_id",char_id)
    c.close()
    assert char_id, "no zone server packet"
    # map via gateway 16903
    c,_=gw(16903,realm,route)
    tick=int(time.time()*1000)&0xffffffff
    c.sendall(struct.pack("<HIIIII",0x0436,acct,char_id,login1,tick,0)+bytes([sex]))
    data4=read_avail(c,5)
    print(realm,"map reply bytes",len(data4),"head",data4[:8].hex())
    assert len(data4)>0
    c.close()
print("LIVE GATEWAY PROOF OK user",user)
pathlib.Path("/tmp/gw_live_user.txt").write_text(user)
