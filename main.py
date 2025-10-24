import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2
import numpy as np
from PIL import Image, ImageTk
import threading
from typing import Optional
import os
from encryption_utils import double_pendulum_chaos, lorenz_chaos, hybrid_keys, encrypt_image, decrypt_image

class ImageEncryptionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Image Encryption")
        
        # Variables
        self.input_image_path: Optional[str] = None
        self.encrypted_image = None
        self.decrypted_image = None
        self.keys = None
        
        # Parameters
        self.t_max = tk.DoubleVar(value=200.0)
        self.dt = tk.DoubleVar(value=0.01)
        self.theta1 = tk.DoubleVar(value=1.0)
        self.theta2 = tk.DoubleVar(value=0.5)
        self.p1 = tk.DoubleVar(value=0.1)
        self.p2 = tk.DoubleVar(value=0.05)
        
        self.setup_ui()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Image preview frame
        preview_frame = ttk.LabelFrame(main_frame, text="Image Preview", padding="5")
        preview_frame.grid(row=0, column=0, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.preview_label = ttk.Label(preview_frame)
        self.preview_label.grid(row=0, column=0, padx=5, pady=5)
        
        # Parameters frame
        params_frame = ttk.LabelFrame(main_frame, text="Parameters", padding="5")
        params_frame.grid(row=0, column=1, padx=5, pady=5, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Parameter inputs
        param_entries = [
            ("Time Max:", self.t_max),
            ("dt:", self.dt),
            ("Theta 1:", self.theta1),
            ("Theta 2:", self.theta2),
            ("p1:", self.p1),
            ("p2:", self.p2)
        ]
        
        for i, (label, var) in enumerate(param_entries):
            ttk.Label(params_frame, text=label).grid(row=i, column=0, padx=5, pady=2, sticky=tk.W)
            ttk.Entry(params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5, pady=2)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(buttons_frame, text="Select Image", command=self.select_image).grid(row=0, column=0, padx=5)
        ttk.Button(buttons_frame, text="Encrypt", command=self.encrypt_image).grid(row=0, column=1, padx=5)
        ttk.Button(buttons_frame, text="Decrypt", command=self.decrypt_image).grid(row=0, column=2, padx=5)
        ttk.Button(buttons_frame, text="Save Result", command=self.save_result).grid(row=0, column=3, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        self.status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
    def select_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif")]
        )
        if file_path:
            self.input_image_path = file_path
            self.load_preview(file_path)
            self.status_var.set("Image loaded successfully")
            
    def load_preview(self, image_path):
        # Load and resize image for preview
        image = Image.open(image_path)
        image.thumbnail((300, 300))  # Resize for preview
        photo = ImageTk.PhotoImage(image)
        self.preview_label.configure(image=photo)
        self.preview_label.image = photo  # Keep a reference
        
    def encrypt_image(self):
        if not self.input_image_path:
            messagebox.showerror("Error", "Please select an image first")
            return
            
        def encrypt_thread():
            try:
                self.status_var.set("Encrypting...")
                self.root.update()
                
                # Generate keys
                t_max = self.t_max.get()
                dt = self.dt.get()
                double_pendulum_keys = double_pendulum_chaos(
                    t_max, dt, self.theta1.get(), self.theta2.get(),
                    self.p1.get(), self.p2.get()
                )
                lorenz_keys = lorenz_chaos(t_max, dt)
                self.keys = hybrid_keys(double_pendulum_keys, lorenz_keys)
                
                # Read and encrypt image
                image = cv2.imread(self.input_image_path)
                self.encrypted_image = encrypt_image(image, self.keys)
                
                # Update preview
                self.show_result_preview(self.encrypted_image)
                self.status_var.set("Encryption complete")
                
            except Exception as e:
                messagebox.showerror("Error", f"Encryption failed: {str(e)}")
                self.status_var.set("Encryption failed")
                
        threading.Thread(target=encrypt_thread, daemon=True).start()
        
    def decrypt_image(self):
        if self.encrypted_image is None or self.keys is None:
            messagebox.showerror("Error", "Please encrypt an image first")
            return
            
        def decrypt_thread():
            try:
                self.status_var.set("Decrypting...")
                self.root.update()
                
                self.decrypted_image = decrypt_image(self.encrypted_image, self.keys)
                self.show_result_preview(self.decrypted_image)
                self.status_var.set("Decryption complete")
                
            except Exception as e:
                messagebox.showerror("Error", f"Decryption failed: {str(e)}")
                self.status_var.set("Decryption failed")
                
        threading.Thread(target=decrypt_thread, daemon=True).start()
        
    def show_result_preview(self, image):
        # Convert OpenCV image to PIL format for preview
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(image_rgb)
        pil_image.thumbnail((300, 300))  # Resize for preview
        photo = ImageTk.PhotoImage(pil_image)
        self.preview_label.configure(image=photo)
        self.preview_label.image = photo  # Keep a reference
        
    def save_result(self):
        if self.encrypted_image is None and self.decrypted_image is None:
            messagebox.showerror("Error", "No processed image to save")
            return
            
        save_path = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG files", "*.jpg")]
        )
        
        if save_path:
            try:
                image_to_save = self.encrypted_image if self.encrypted_image is not None else self.decrypted_image
                cv2.imwrite(save_path, image_to_save)
                self.status_var.set("Image saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save image: {str(e)}")

def main():
    root = tk.Tk()
    app = ImageEncryptionGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()