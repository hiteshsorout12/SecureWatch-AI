from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa

import datetime
import ipaddress
import os

# Create ssl folder
os.makedirs("ssl", exist_ok=True)

# Generate private key
key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048
)

# Subject
subject = issuer = x509.Name([
    x509.NameAttribute(NameOID.COUNTRY_NAME, "IN"),
    x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Haryana"),
    x509.NameAttribute(NameOID.LOCALITY_NAME, "Mathura"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "SecureWatch AI"),
    x509.NameAttribute(NameOID.COMMON_NAME, "192.168.1.39"),
])

cert = (
    x509.CertificateBuilder()
    .subject_name(subject)
    .issuer_name(issuer)
    .public_key(key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(datetime.datetime.utcnow())
    .not_valid_after(
        datetime.datetime.utcnow() + datetime.timedelta(days=3650)
    )
    .add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
            x509.IPAddress(ipaddress.ip_address("192.168.1.39")),
        ]),
        critical=False,
    )
    .sign(key, hashes.SHA256())
)

# Save certificate
with open("ssl/cert.pem", "wb") as f:
    f.write(cert.public_bytes(serialization.Encoding.PEM))

# Save private key
with open("ssl/key.pem", "wb") as f:
    f.write(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        )
    )

print("✅ SSL certificate generated successfully!")
print("📁 ssl/cert.pem")
print("📁 ssl/key.pem")