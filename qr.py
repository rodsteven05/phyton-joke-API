import qrcode
from IPython.display import Image, display

# Function to generate and show QR code in Jupyter

def generate_qr(data: str, box_size: int = 10, border: int = 4,
                fill_color: str = "black", back_color: str = "white",
                filename: str = None):
    """
    Generate a QR code and display it in Jupyter Notebook.

    Parameters:
        data (str): Text or URL to encode.
        box_size (int): Size of each box in pixels.
        border (int): Border thickness (in boxes).
        fill_color (str): QR code color.
        back_color (str): Background color.
        filename (str, optional): If provided, saves the QR to this file.
    """
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color=fill_color, back_color=back_color)

    if filename:
        img.save(filename)
        print(f"QR code saved as {filename}")

    # Show inside Jupyter
    display(img)

# Creating a QRcode for the following:
# You can try from 1 to 6 sample to generate the QR Code

# 1. URL = https://facebook.com
# 2. Telephone = tel:09214542120
# 3. SMS = smsto:09214542120:Hellooo, Musta na u?
# 4. Enail = mailto:it312@gmail.com:Testing Email
# 5. Text = Hello, I Love IT312 - Intregrative Programming
# 6. Geolocation = geo:7.3136286,125.6703633?site=DNSC



qrData = "Hello, I Love IT312 - Intregrative Programming"


# Example usage
generate_qr(qrData, box_size=8, border=2)