# JARVIS Mobile — HTTPS with mkcert (LAN Setup)

The JARVIS mobile companion works over HTTP on LAN by default. For Web Push notifications
and secure Bearer token transport, set up HTTPS using mkcert.

## Why HTTPS

- Web Push requires a secure origin (HTTPS or localhost)
- Browser security policies block push subscription on plain HTTP
- Bearer tokens should not travel in cleartext

## Install mkcert

### Windows (Chocolatey)
```powershell
choco install mkcert
```

### Windows (manual)
Download from https://github.com/FiloSottile/mkcert/releases and add to PATH.

## Generate a Certificate

```powershell
# Install the local CA (only once per machine)
mkcert -install

# Generate cert for your local IP (find it with ipconfig)
mkcert 192.168.1.100 localhost 127.0.0.1 ::1
```

This creates two files:
- `192.168.1.100+3.pem` — certificate
- `192.168.1.100+3-key.pem` — private key

## Configure JARVIS Backend

Copy the certificate files to the JARVIS `data/` directory:

```powershell
copy "192.168.1.100+3.pem" C:\Users\<you>\AppData\Local\JARVIS\data\tls_cert.pem
copy "192.168.1.100+3-key.pem" C:\Users\<you>\AppData\Local\JARVIS\data\tls_key.pem
```

Edit `backend/config.py` (or the JARVIS settings) to enable TLS:

```python
TLS_CERT = "data/tls_cert.pem"
TLS_KEY  = "data/tls_key.pem"
```

Restart JARVIS. The backend will now listen on HTTPS.

## Trust the Certificate on Mobile

1. Navigate to `http://192.168.1.100:8000/api/mobile/ca-cert` to download the root CA
   (or copy `rootCA.pem` from `%LOCALAPPDATA%\mkcert` to your phone)
2. On Android: Settings → Security → Install certificate → CA certificate
3. On iOS: Settings → General → VPN & Device Management → install profile

## Web Push After HTTPS

Once HTTPS is active:
1. Open `https://192.168.1.100:8000/mobile.html` on your phone
2. Log in with your Bearer token
3. JARVIS will ask for push notification permission
4. Accept — push subscriptions are now stored
5. Radar nudges and briefings will appear as phone notifications

## Troubleshooting

- **Browser blocks connection**: Ensure you trusted the CA on the device
- **Push subscription fails**: Confirm you're on HTTPS, not HTTP
- **SmartScreen warning**: Expected on Windows — the cert is locally trusted, not publicly signed
