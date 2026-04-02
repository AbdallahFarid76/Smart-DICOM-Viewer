import pydicom
import numpy as np
import os, openpyxl
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

class DicomApp:
    def __init__(self, master):
        self.master = master
        self.master.geometry("1100x650")
        self.master.title("DICOM Files Viewer")

        self.img_display = None
        self.val_name = None
        self.val_id = None
        self.val_mod = None
        self.ui()

    def ui(self):
        self.master.configure(bg="#f0f0f0")

        ctk.CTkButton(
            self.master, text="Load DICOM File",
            width=220, height=50,
            font=("Arial", 16, "bold"),
            fg_color="#0077cc", hover_color="#005fa3",
            command=self.load_dicom
        ).place(x=20, y=20)

        ctk.CTkButton(
            self.master, text=" Export to Excel File",
            width=220, height=50,
            font=("Arial", 16, "bold"),
            fg_color="#228B22", hover_color="#1c6d1c",
            command=self.export_action
        ).place(x=260, y=20)

        ctk.CTkLabel(self.master, text="Name :", font=("Arial", 14, "bold")).place(x=20, y=120)
        self.val_name = ctk.CTkLabel(self.master, text="", font=("Arial", 14), text_color="#333333", width=220, fg_color="#fce5cd")
        self.val_name.place(x=120, y=120)

        ctk.CTkLabel(self.master, text="ID :", font=("Arial", 14, "bold")).place(x=20, y=170)
        self.val_id = ctk.CTkLabel(self.master, text="", font=("Arial", 14), text_color="#333333", width=220, fg_color="#fce5cd")
        self.val_id.place(x=120, y=170)

        ctk.CTkLabel(self.master, text="Modality :", font=("Arial", 14, "bold")).place(x=20, y=220)
        self.val_mod = ctk.CTkLabel(self.master, text="", font=("Arial", 14), text_color="#333333", width=220, fg_color="#fce5cd")
        self.val_mod.place(x=120, y=220)

        self.img_display = ctk.CTkLabel(
            self.master, text="No Image",
            fg_color="white", text_color="black",
            font=("Arial", 16), width=350, height=250
        )
        self.img_display.place(x=400, y=80)

    def load_dicom(self):
        dicom_file = filedialog.askopenfilename(title="Select DICOM file", filetypes=[("DICOM files", "*.dcm")])
        if not dicom_file:
            return
        dcm = pydicom.dcmread(dicom_file)
        patient_name = dcm.PatientName if "PatientName" in dcm else "Unknown"
        patient_id   = dcm.PatientID if "PatientID" in dcm else "Unknown"
        modality     = dcm.Modality if "Modality" in dcm else "Unknown"
        self.val_name.configure(text=str(patient_name))
        self.val_id.configure(text=str(patient_id))
        self.val_mod.configure(text=str(modality))
        if "PixelData" in dcm:
            pixel_array = dcm.pixel_array
            if pixel_array.ndim == 2:
                img = Image.fromarray(pixel_array).convert("L")
            else:
                img = Image.fromarray(pixel_array)
            img.thumbnail((630, 480))
            tk_img = ImageTk.PhotoImage(img)
            self.img_display.configure(image=tk_img, text="")
            self.img_display.image = tk_img
        else:
            messagebox.showinfo("Info", "This DICOM file has no image data.")
        self.master.title(f"DICOM Viewer - {dicom_file}")

    def save_excel(self, pname, pid, mod):
        excel_file = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")], title="Save Excel File")
        if not excel_file:
            return
        if not os.path.exists(excel_file):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Patients"
            ws.append(["Patient Name", "Patient ID", "Modality"])
            wb.save(excel_file)
        wb = openpyxl.load_workbook(excel_file)
        ws = wb.active
        ws.append([pname, pid, mod])
        wb.save(excel_file)
        messagebox.showinfo("Success", f"Data saved in:\n{excel_file}")

    def export_action(self):
        pname = self.val_name.cget("text")
        pid   = self.val_id.cget("text")
        mod   = self.val_mod.cget("text")
        if not (pname and pid and mod):
            messagebox.showwarning("Warning", "Please load patient data before saving!")
            return
        self.save_excel(pname, pid, mod)

if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app = DicomApp(root)
    root.mainloop()

