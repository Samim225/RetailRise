import tkinter as tk
class Return(tk.Toplevel):
    
    def __init__(self,master= None):

        super().__init__(master)
        self.title("Return")
        self.geometry("500x600")
        self.resizable(False,False)
        self._row_id_map = []
        self._selected_doc_id = None
        self.ui()
    def ui(self):
        frame = tk.Frame(self)
        frame.pack(fill=tk.BOTH,expand=True)
        tk.Label(frame, text="به زودی", font=("Consolas" ,30)).grid(row=5,column=5)