import qrcode
import sys
import os

if len(sys.argv) < 3:
    print("Usage: python generate_qr.py <url> <output_path>")
    sys.exit(1)

url = sys.argv[1]
output_path = sys.argv[2]

qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_H,
    box_size=10,
    border=4,
)
qr.add_data(url)
qr.make(fit=True)

img = qr.make_image(fill_color="black", back_color="white")
img.save(output_path)
print(f"QR Code successfully saved to {output_path}")
