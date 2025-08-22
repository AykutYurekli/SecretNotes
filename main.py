import tkinter
from tkinter import PhotoImage
from tkinter import messagebox
import os
import bcrypt
import base64
from cryptography.fernet import Fernet
import hashlib




window = tkinter.Tk()
window.title("Secret Notes")
window.minsize(400, 600)

myImage = PhotoImage(file="secret.png")
mySmallImage = myImage.subsample(2, 2)
imageLabel = tkinter.Label(window, image=mySmallImage)
imageLabel.pack(pady=20)


def generate_key(master_key: str):
    digest = hashlib.sha256(master_key.encode()).digest()
    digest_32 = digest[:32]
    fernet_key = base64.urlsafe_b64encode(digest_32)
    return fernet_key

def save_encrypt():
    title = myEntry1.get()
    secret = myText.get("1.0", "end-1c")
    master_key = myEntry2.get()

    if not title or not secret or not master_key:
        messagebox.showwarning("Missing", "please fill all fields!")
        return
    folder = "Secret Notes"
    if not os.path.exists(folder):
        os.makedirs(folder)
    hashed = bcrypt.hashpw(master_key.encode(), bcrypt.gensalt())
    fernet_key = generate_key(master_key)
    fernet = Fernet(fernet_key)
    encrypted_secret = fernet.encrypt(secret.encode())

    filename = os.path.join(folder, f"{title}.txt")

    with open(filename, "wb") as f:
        f.write(hashed + b"\n")
        f.write(encrypted_secret)
    with open(filename, "wb") as f:
        f.write(hashed + b"\n")
        f.write(encrypted_secret)

    messagebox.showinfo("Success", f"note saved: {filename}")

def decrypt():
    title = myEntry1.get()
    master_key = myEntry2.get()

    if not title or not master_key:
        messagebox.showwarning("Missing", "title and master key required!")
        return
    folder = "Secret Notes"
    filename = os.path.join(folder, f"{title}.txt")

    try:
        with open(filename, "rb") as f:
            lines = f.readlines()
            stored_hash = lines[0].strip()
            encrypted_secret = lines[1].strip()
    except FileNotFoundError:
        messagebox.showerror("Error", f"{filename} not found!")
        return

    if not bcrypt.checkpw(master_key.encode(), stored_hash):
        messagebox.showerror("Error", "wrong master key!")
        return

    fernet_key = generate_key(master_key)
    fernet = Fernet(fernet_key)
    decrypted_secret = fernet.decrypt(encrypted_secret).decode()

    myText.delete("1.0", "end")
    myText.insert("1.0", decrypted_secret)
    messagebox.showinfo("Success", "note decrypted successfully!")


myLabel1 = tkinter.Label(window, text="Enter your title")
myLabel1.config(font=("Arial", 15))
myLabel1.pack(pady=10)

myEntry1 = tkinter.Entry(width=40)
myEntry1.pack(pady=10)

myLabel2 = tkinter.Label(window, text="Enter your secret")
myLabel2.config(font=("Arial", 15))
myLabel2.pack(pady=10)

myText = tkinter.Text(window)
myText.pack(pady=10)
myText.config(font=("Arial", 10),width=40,height=8)

myLabel3 = tkinter.Label(window, text="Enter your master key")
myLabel3.config(font=("Arial", 15))
myLabel3.pack(pady=10)

myEntry2 = tkinter.Entry(width=40)
myEntry2.pack(pady=5)

myButton1 = tkinter.Button(window, text="Save & Encrypt", command=save_encrypt)
myButton1.config(font=("Arial", 10))
myButton1.pack(pady=5)

myButton2 = tkinter.Button(window, text="Decrypt", command=decrypt)
myButton2.config(font=("Arial", 10))
myButton2.pack(pady=5)


window.mainloop()