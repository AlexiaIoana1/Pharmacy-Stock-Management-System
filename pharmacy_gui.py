import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import webbrowser
import tempfile
import sys
import copy

try:
    from pharmacy_backend import PharmacyDataProcessor, filter_medications_by_category, get_low_stock_medications
except ImportError:
    messagebox.showerror("Eroare", "Nu s-a putut importa modulul pharmacy_backend.py")
    sys.exit(1)

def indent(elem, level=0):
    i = "\n" + level * "  "
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = i + "  "
        for child in elem:
            indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = i
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = i
    return elem

class PharmacyApp:
    """Interfața grafică pentru aplicația de gestiune a stocului de medicamente"""

    def __init__(self, root):
        self.root = root
        self.root.title("Gestiune Stoc Farmacie")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)

        # Instanțiere procesorul de date
        self.processor = PharmacyDataProcessor()

        # Variabile pentru căile fișierelor
        self.xml_file_path = tk.StringVar()
        self.xsd_file_path = tk.StringVar()
        self.json_file_path = tk.StringVar()
        self.json_schema_path = tk.StringVar()

        # Variabilă pentru sursa datelor curentă (XML sau JSON)
        self.current_data_source = tk.StringVar(self.root)
        self.current_data_source.set("XML")

        # Stochez o copie a datelor originale pentru a permite modificări
        self.original_medications = []
        self.current_medications = []

        self.create_widgets()

        self.clear_table()

    def create_widgets(self):
        """Creează elementele de interfață grafică"""
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Tab pentru încărcare și validare fișiere
        files_tab = ttk.Frame(notebook)
        notebook.add(files_tab, text="Încărcare și Validare Fișiere")

        # Tab pentru vizualizare și filtrare date
        data_tab = ttk.Frame(notebook)
        notebook.add(data_tab, text="Vizualizare Date")

        # Populează tab-ul pentru încărcare și validare fișiere
        self.create_files_tab(files_tab)

        # Populează tab-ul pentru vizualizare date
        self.create_data_tab(data_tab)

    def create_files_tab(self, parent):
        """Creează conținutul tab-ului pentru încărcare și validare fișiere"""
        # Frame pentru fișiere XML
        xml_frame = ttk.LabelFrame(parent, text="Fișiere XML")
        xml_frame.pack(fill=tk.X, padx=10, pady=5)

        # Secțiunea pentru selectarea și încărcarea fișierului XML
        ttk.Label(xml_frame, text="Fișier XML:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(xml_frame, textvariable=self.xml_file_path, width=60).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(xml_frame, text="Caută", command=self.browse_xml_file).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(xml_frame, text="Încarcă", command=self.load_xml_file).grid(row=0, column=3, padx=5, pady=5)

        # Secțiunea pentru selectarea schemei XSD
        ttk.Label(xml_frame, text="Schema XSD:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(xml_frame, textvariable=self.xsd_file_path, width=60).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(xml_frame, text="Caută", command=self.browse_xsd_file).grid(row=1, column=2, padx=5, pady=5)
        ttk.Button(xml_frame, text="Validează", command=self.validate_xml).grid(row=1, column=3, padx=5, pady=5)

        # Frame pentru fișiere JSON
        json_frame = ttk.LabelFrame(parent, text="Fișiere JSON")
        json_frame.pack(fill=tk.X, padx=10, pady=5)

        # Secțiunea pentru selectarea și încărcarea fișierului JSON
        ttk.Label(json_frame, text="Fișier JSON:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(json_frame, textvariable=self.json_file_path, width=60).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(json_frame, text="Caută", command=self.browse_json_file).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(json_frame, text="Încarcă", command=self.load_json_file).grid(row=0, column=3, padx=5, pady=5)

        # Secțiunea pentru selectarea schemei JSON
        ttk.Label(json_frame, text="Schema JSON:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Entry(json_frame, textvariable=self.json_schema_path, width=60).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(json_frame, text="Caută", command=self.browse_json_schema).grid(row=1, column=2, padx=5, pady=5)
        ttk.Button(json_frame, text="Validează", command=self.validate_json).grid(row=1, column=3, padx=5, pady=5)

        # Frame pentru mesaje de validare
        validation_frame = ttk.LabelFrame(parent, text="Rezultate Validare")
        validation_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.validation_text = tk.Text(validation_frame, height=10, wrap=tk.WORD)
        self.validation_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Adăugăm un buton pentru transformarea XML prin XSL
        xsl_frame = ttk.LabelFrame(parent, text="Transformare XSL")
        xsl_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(xsl_frame, text="Fișier XSL:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.xsl_file_path = tk.StringVar()
        ttk.Entry(xsl_frame, textvariable=self.xsl_file_path, width=60).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(xsl_frame, text="Caută", command=self.browse_xsl_file).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(xsl_frame, text="Transformă", command=self.transform_xml_with_xsl).grid(row=0, column=3, padx=5,
                                                                                           pady=5)
    def create_data_tab(self, parent):
        """Creează conținutul tab-ului pentru vizualizare și filtrare date"""
        # Frame pentru opțiuni de filtrare
        filter_frame = ttk.LabelFrame(parent, text="Afișare date stocate")
        filter_frame.pack(fill=tk.X, padx=10, pady=5)

        # Radio buttons pentru selectarea sursei de date
        ttk.Label(filter_frame, text="Sursă date:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        ttk.Radiobutton(filter_frame, text="XML", variable=self.current_data_source, value="XML").grid(row=0, column=1, padx=5, pady=5)
        ttk.Radiobutton(filter_frame, text="JSON", variable=self.current_data_source, value="JSON").grid(row=0, column=2, padx=5, pady=5)

        ttk.Button(filter_frame, text="Actualizează Tabelul", command=self.update_data_view).grid(row=0, column=4, padx=5, pady=5)

        # Butoane pentru manipulare date
        ttk.Button(filter_frame, text="Introdu Date", command=self.introduce_data).grid(row=1, column=0, padx=5, pady=5)
        ttk.Button(filter_frame, text="Șterge Date", command=self.delete_data).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(filter_frame, text="Caută Date", command=self.search_data).grid(row=1, column=2, padx=5, pady=5)

        # Butoane pentru salvare și revenire
        ttk.Button(filter_frame, text="Salvează Modificări", command=self.save_current_data).grid(row=1, column=3, padx=5, pady=5)
        ttk.Button(filter_frame, text="Anulează Modificări", command=self.revert_changes).grid(row=1, column=4, padx=5, pady=5)

        # Frame pentru tabel de date
        table_frame = ttk.LabelFrame(parent, text="Medicamente")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Crearea tabelului
        columns = ('cod', 'denumire', 'categorie', 'producator', 'pret', 'cantitate', 'lot', 'data_expirare', 'cu_reteta', 'forma', 'furnizor')
        self.table = ttk.Treeview(table_frame, columns=columns, show='headings')

        # Definirea header-elor pentru coloane
        self.table.heading('cod', text='Cod')
        self.table.heading('denumire', text='Denumire')
        self.table.heading('categorie', text='Categorie')
        self.table.heading('producator', text='Producător')
        self.table.heading('pret', text='Preț')
        self.table.heading('cantitate', text='Cantitate')
        self.table.heading('lot', text='Lot')
        self.table.heading('data_expirare', text='Data Expirare')
        self.table.heading('cu_reteta', text='Cu Rețetă')
        self.table.heading('forma', text='Forma')
        self.table.heading('furnizor', text='Furnizor')

        # Setarea lățimilor pentru coloane
        self.table.column('cod', width=60)
        self.table.column('denumire', width=150)
        self.table.column('categorie', width=100)
        self.table.column('producator', width=120)
        self.table.column('pret', width=70)
        self.table.column('cantitate', width=70)
        self.table.column('lot', width=100)
        self.table.column('data_expirare', width=100)
        self.table.column('cu_reteta', width=80)
        self.table.column('forma', width=100)
        self.table.column('furnizor', width=100)

        # Scrollbar pentru tabel
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table.yview)
        self.table.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.table.pack(fill=tk.BOTH, expand=True)

        # Separator vizual
        ttk.Separator(parent, orient="horizontal").pack(fill=tk.X, padx=10, pady=10)

        # Buton pentru statistici generale
        ttk.Button(parent, text="Statistici Generale", command=self.generate_general_statistics).pack(pady=5)

        # Casetă pentru afișarea statisticilor
        self.stats_text = tk.Text(parent, height=13, wrap=tk.WORD)
        self.stats_text.pack(fill=tk.X, padx=10, pady=5)

        # Delimitări între coloane
        style = ttk.Style()
        style.configure("Treeview", rowheight=25, borderwidth=1, relief="solid")
        style.configure("Treeview.Heading", font=('Arial', 10, 'bold'))

    def browse_xml_file(self):
        """Deschide dialog pentru selectarea fișierului XML"""
        filename = filedialog.askopenfilename(filetypes=[("XML files", "*.xml"), ("All files", "*.*")])
        if filename:
            self.xml_file_path.set(filename)

    def browse_xsd_file(self):
        """Deschide dialog pentru selectarea fișierului XSD"""
        filename = filedialog.askopenfilename(filetypes=[("XSD files", "*.xsd"), ("All files", "*.*")])
        if filename:
            self.xsd_file_path.set(filename)

    def browse_json_file(self):
        """Deschide dialog pentru selectarea fișierului JSON"""
        filename = filedialog.askopenfilename(filetypes=[("JSON files", "*.json"), ("All files", "*.*")])
        if filename:
            self.json_file_path.set(filename)

    def browse_json_schema(self):
        """Deschide dialog pentru selectarea schemei JSON"""
        filename = filedialog.askopenfilename(filetypes=[("JSON Schema files", "*.json"), ("All files", "*.*")])
        if filename:
            self.json_schema_path.set(filename)

    def browse_xsl_file(self):
        """Deschide dialog pentru selectarea fișierului XSL"""
        filename = filedialog.askopenfilename(filetypes=[("XSL files", "*.xsl"), ("All files", "*.*")])
        if filename:
            self.xsl_file_path.set(filename)

    def load_xml_file(self):
        """Încarcă fișierul XML selectat"""
        if not self.xml_file_path.get():
            messagebox.showerror("Eroare", "Selectați un fișier XML!")
            return

        success, message = self.processor.load_xml(self.xml_file_path.get())
        self.validation_text.delete(1.0, tk.END)
        self.validation_text.insert(tk.END, message)

    def load_json_file(self):
        """Încarcă fișierul JSON selectat"""
        if not self.json_file_path.get():
            messagebox.showerror("Eroare", "Selectați un fișier JSON!")
            return

        success, message = self.processor.load_json(self.json_file_path.get())
        self.validation_text.delete(1.0, tk.END)
        self.validation_text.insert(tk.END, message)

    def validate_xml(self):
        """Validează fișierul XML cu schema XSD"""
        if not self.xml_file_path.get() or not self.xsd_file_path.get():
            messagebox.showerror("Eroare", "Selectați atât fișierul XML cât și schema XSD!")
            return

        success, message = self.processor.validate_xml_with_xsd(self.xml_file_path.get(), self.xsd_file_path.get())
        self.validation_text.delete(1.0, tk.END)
        self.validation_text.insert(tk.END, message)

    def validate_json(self):
        """Validează fișierul JSON cu schema JSON"""
        if not self.json_file_path.get() or not self.json_schema_path.get():
            messagebox.showerror("Eroare", "Selectați atât fișierul JSON cât și schema JSON!")
            return

        success, message = self.processor.validate_json_with_schema(self.json_file_path.get(),
                                                                    self.json_schema_path.get())
        self.validation_text.delete(1.0, tk.END)
        self.validation_text.insert(tk.END, message)

    def transform_xml_with_xsl(self):
        """Transformă XML folosind foaia de stil XSL și afișează rezultatul"""
        if not self.xml_file_path.get() or not self.xsl_file_path.get():
            messagebox.showerror("Eroare", "Selectați atât fișierul XML cât și foaia de stil XSL!")
            return

        try:
            # Importăm lxml pentru transformarea XSL
            from lxml import etree

            # Încărcăm XML și XSL
            xml_doc = etree.parse(self.xml_file_path.get())
            xsl_doc = etree.parse(self.xsl_file_path.get())

            # Creăm transformatorul
            transform = etree.XSLT(xsl_doc)

            # Aplicăm transformarea
            result = transform(xml_doc)

            # Salvăm rezultatul într-un fișier temporar
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.html')
            temp_file.write(etree.tostring(result, pretty_print=True))
            temp_file.close()

            # Deschidem fișierul în browser
            webbrowser.open('file://' + temp_file.name)

            self.validation_text.delete(1.0, tk.END)
            self.validation_text.insert(tk.END, f"Transformare reușită! Rezultatul a fost deschis în browser.")

        except Exception as e:
            self.validation_text.delete(1.0, tk.END)
            self.validation_text.insert(tk.END, f"Eroare la transformarea XSL: {str(e)}")

    def update_data_view(self):
        """Actualizează tabelul cu datele din sursa curentă (XML sau JSON)"""
        # Șterge datele existente din tabel
        self.clear_table()

        # Obține medicamentele din sursa curentă
        medications = []
        if self.current_data_source.get() == "XML" and self.processor.xml_data is not None:
            medications = self.processor.get_medications_from_xml()
        elif self.current_data_source.get() == "JSON" and self.processor.json_data is not None:
            medications = self.processor.get_medications_from_json()

        # Salvăm medicamentele originale și curente
        self.original_medications = copy.deepcopy(medications)
        self.current_medications = copy.deepcopy(medications)

        # Populează tabelul cu medicamente
        self.populate_table(self.table, self.current_medications)

    def save_current_data(self):
        """Salvează modificările curente în fișierul original XML sau JSON"""
        if not self.current_medications:
            messagebox.showerror("Eroare", "Nu există date de salvat!")
            return

        try:
            if self.current_data_source.get() == "XML" and self.xml_file_path.get():
                self._save_xml_data()
            elif self.current_data_source.get() == "JSON" and self.json_file_path.get():
                self._save_json_data()
            else:
                messagebox.showerror("Eroare", "Selectați mai întâi o sursă de date validă!")
                return

            messagebox.showinfo("Succes", "Datele au fost salvate cu succes!")
        except Exception as e:
            messagebox.showerror("Eroare", f"Eroare la salvarea datelor: {str(e)}")

    def clear_table(self):
        """Șterge toate datele din tabel"""
        for item in self.table.get_children():
            self.table.delete(item)

    def populate_table(self, table, medications):
        """Populează un tabel cu lista de medicamente"""
        for med in medications:
            values = (
                med.get('cod', ''),
                med.get('denumire', ''),
                med.get('categorie', ''),
                med.get('producator', ''),
                med.get('pret', ''),
                med.get('cantitate', ''),
                med.get('lot', ''),
                med.get('data_expirare', ''),
                med.get('cu_reteta', ''),
                med.get('forma', ''),
                med.get('furnizor', '')
            )
            table.insert('', tk.END, values=values)

    def introduce_data(self):
        """Deschide o fereastră pentru introducerea unui nou medicament"""
        # Verificăm dacă avem date încărcate
        if not self.current_medications:
            messagebox.showerror("Eroare", "Încărcați mai întâi un fișier XML sau JSON!")
            return

        # Creăm o fereastră nouă pentru introducere date
        intro_window = tk.Toplevel(self.root)
        intro_window.title("Introducere Medicament Nou")
        intro_window.geometry("500x600")

        # Câmpuri pentru introducerea datelor
        campos = [
            ('Cod', 'cod'),
            ('Denumire', 'denumire'),
            ('Categorie', 'categorie'),
            ('Producător', 'producator'),
            ('Preț', 'pret'),
            ('Cantitate', 'cantitate'),
            ('Lot', 'lot'),
            ('Data Expirare', 'data_expirare'),
            ('Cu Rețetă (Da/Nu)', 'cu_reteta'),
            ('Formă', 'forma'),
            ('Furnizor', 'furnizor')
        ]

        # Variabile pentru câmpuri
        entry_vars = {}
        for i, (label, key) in enumerate(campos):
            ttk.Label(intro_window, text=label + ":").grid(row=i, column=0, sticky=tk.W, padx=10, pady=5)
            entry_vars[key] = tk.StringVar()
            ttk.Entry(intro_window, textvariable=entry_vars[key], width=40).grid(row=i, column=1, padx=10, pady=5)

        def save_new_medication():
            """Salvează medicamentul nou introdus"""
            # Construirea dicționarului pentru noul medicament
            new_med = {key: var.get() for key, var in entry_vars.items()}

            # Validarea datelor minime necesare
            if not new_med['cod'] or not new_med['denumire']:
                messagebox.showerror("Eroare", "Cod și Denumire sunt obligatorii!")
                return

            # Verificare dacă există deja un medicament cu acest cod
            for med in self.current_medications:
                if med['cod'] == new_med['cod']:
                    messagebox.showerror("Eroare", f"Există deja un medicament cu codul {new_med['cod']}!")
                    return

            # Adăugare medicamentul nou
            self.current_medications.append(new_med)

            # Actualizare tabelul
            self.clear_table()
            self.populate_table(self.table, self.current_medications)

            intro_window.destroy()

        ttk.Button(intro_window, text="Salvează", command=save_new_medication).grid(row=len(campos), column=0, columnspan=2, pady=10)

    def delete_data(self):
        """Șterge un medicament selectat"""
        # Verificare dacă există un medicament selectat
        selected_item = self.table.selection()
        if not selected_item:
            messagebox.showerror("Eroare", "Selectați un medicament pentru ștergere!")
            return

        # Preluarea datelor medicamentului selectat
        selected_values = self.table.item(selected_item[0])['values']
        cod_medicament = selected_values[0]  # Codul este primul element

        # Ștergerea medicamentul din lista curentă
        self.current_medications = [med for med in self.current_medications if med['cod'] != cod_medicament]

        # Actualizarea tabelul
        self.clear_table()
        self.populate_table(self.table, self.current_medications)

    def search_data(self):
        """Caută medicamente după criteriu"""

        search_window = tk.Toplevel(self.root)
        search_window.title("Căutare Medicamente")
        search_window.geometry("400x200")

        # Câmpuri pentru criteriul de căutare
        ttk.Label(search_window, text="Criteriu de căutare:").pack(pady=5)
        search_var = tk.StringVar()
        ttk.Entry(search_window, textvariable=search_var, width=40).pack(pady=5)

        # Selectarea câmpului după care să se caute
        ttk.Label(search_window, text="Caută după:").pack(pady=5)
        search_field = tk.StringVar(value="denumire")
        search_fields = ["cod", "denumire", "categorie", "producator", "pret", "furnizor"]
        search_dropdown = ttk.Combobox(search_window, textvariable=search_field, values=search_fields, state="readonly")
        search_dropdown.pack(pady=5)

        def perform_search():
            """Realizează căutarea efectivă"""
            search_term = search_var.get().lower()
            field = search_field.get()

            # Filtrarea medicamentelelor după criteriul de căutare
            filtered_meds = [
                med for med in self.current_medications
                if search_term in str(med.get(field, '')).lower()
            ]

            # Actualizarea tabelului cu rezultatele căutării
            self.clear_table()
            self.populate_table(self.table, filtered_meds)

            search_window.destroy()

        ttk.Button(search_window, text="Caută", command=perform_search).pack(pady=10)

    def _save_xml_data(self):
        """Salvează doar <medicamente> în XML, păstrând <categorii>, <furnizori>, <inventare> și ordinea exactă"""

        import xml.etree.ElementTree as ET

        # Încarcă structura originală
        original_tree = ET.parse(self.xml_file_path.get())
        farmacie_elem = original_tree.getroot()

        # Extrage și elimină elementele existente
        categorii_elem = farmacie_elem.find('categorii')
        furnizori_elem = farmacie_elem.find('furnizori')
        inventare_elem = farmacie_elem.find('inventare')
        old_medicamente = farmacie_elem.find('medicamente')

        for el in [categorii_elem, furnizori_elem, old_medicamente, inventare_elem]:
            if el is not None:
                farmacie_elem.remove(el)

        # Creează mapă nume_furnizor -> id_furnizor
        furnizor_map = {}
        if furnizori_elem is not None:
            for f in furnizori_elem.findall('furnizor'):
                fid = f.attrib.get('id', '')
                fname = f.attrib.get('nume', '')
                if fname:
                    furnizor_map[fname.strip()] = fid

        # Creează <medicamente> nou
        medicamente_elem = ET.Element("medicamente")
        for med in self.current_medications:
            med_elem = ET.SubElement(medicamente_elem, "medicament")
            med_elem.set("id", med.get('cod', ''))
            med_elem.set("categorie_id", med.get('categorie', ''))

            ET.SubElement(med_elem, "denumire").text = med.get('denumire', '')
            ET.SubElement(med_elem, "producator").text = med.get('producator', '')
            ET.SubElement(med_elem, "forma_farmaceutica").text = med.get('forma', '')

            pres = ET.SubElement(med_elem, "prescriptie_necesara")
            pres.text = "true" if med.get('cu_reteta', 'Nu') == "Da" else "false"

            pret_val = med.get('pret', '0 RON').split()
            pret_elem = ET.SubElement(med_elem, "pret")
            pret_elem.text = pret_val[0]
            pret_elem.set("moneda", pret_val[1] if len(pret_val) > 1 else 'RON')

            stoc_elem = ET.SubElement(med_elem, "stoc")
            ET.SubElement(stoc_elem, "cantitate").text = med.get('cantitate', '0')
            ET.SubElement(stoc_elem, "data_expirare").text = med.get('data_expirare', '')
            ET.SubElement(stoc_elem, "lot").text = med.get('lot', '')

            # Înlocuiește numele furnizorului cu id-ul
            furnizor_nume = med.get('furnizor', '')
            furnizor_id = furnizor_map.get(furnizor_nume.strip(), furnizor_nume)
            ET.SubElement(med_elem, "furnizor_id").text = furnizor_id

        # Re-adaugă în ordine corectă
        if categorii_elem is not None:
            farmacie_elem.append(categorii_elem)
        if furnizori_elem is not None:
            farmacie_elem.append(furnizori_elem)
        farmacie_elem.append(medicamente_elem)
        if inventare_elem is not None:
            farmacie_elem.append(inventare_elem)

        # Indentare și salvare
        indent(farmacie_elem)
        tree = ET.ElementTree(farmacie_elem)
        tree.write(self.xml_file_path.get(), encoding='utf-8', xml_declaration=True)

    def _save_json_data(self):
        """Salvează doar medicamentele în JSON, păstrând restul structurii"""
        import copy
        import json

        if not hasattr(self.processor, "json_data") or self.processor.json_data is None:
            messagebox.showerror("Eroare", "Datele JSON nu au fost încărcate corect!")
            return

        json_data = copy.deepcopy(self.processor.json_data)

        if "farmacie" not in json_data:
            messagebox.showerror("Eroare", "Structura JSON invalidă (nu are cheia 'farmacie')")
            return

        # mapare nume -> id pentru furnizori
        furnizori_nume_to_id = {
            f.get("nume", "").strip(): f.get("id", "").strip()
            for f in json_data.get("farmacie", {}).get("furnizori", [])
            if f.get("nume") and f.get("id")
        }

        # mapare nume -> id pentru categorii
        categorii_nume_to_id = {
            c.get("nume", "").strip(): c.get("id", "").strip()
            for c in json_data.get("farmacie", {}).get("categorii", [])
            if c.get("nume") and c.get("id")
        }

        json_data["farmacie"]["medicamente"] = []

        for med in self.current_medications:
            furnizor_nume = med.get('furnizor', '').strip()
            furnizor_id = furnizori_nume_to_id.get(furnizor_nume, furnizor_nume)

            categorie_nume = med.get('categorie', '').strip()
            categorie_id = categorii_nume_to_id.get(categorie_nume, categorie_nume)

            medication = {
                "id": med.get('cod', ''),
                "denumire": med.get('denumire', ''),
                "producator": med.get('producator', ''),
                "forma_farmaceutica": med.get('forma', ''),
                "prescriptie_necesara": med.get('cu_reteta', 'Nu') == 'Da',
                "pret": {
                    "valoare": float(med.get('pret', '0').split()[0]),
                    "moneda": med.get('pret', '0 RON').split()[1] if len(
                        med.get('pret', '0 RON').split()) > 1 else "RON"
                },
                "stoc": {
                    "cantitate": int(med.get('cantitate', '0')),
                    "data_expirare": med.get('data_expirare', ''),
                    "lot": med.get('lot', '')
                },
                "categorie_id": categorie_id,
                "furnizor_id": furnizor_id
            }

            json_data["farmacie"]["medicamente"].append(medication)

        with open(self.json_file_path.get(), 'w', encoding='utf-8') as f:
            json.dump(json_data, f, indent=2, ensure_ascii=False)

    def revert_changes(self):
        """Revine la datele originale"""
        if not self.original_medications:
            messagebox.showerror("Eroare", "Nu există date originale!")
            return

        # Confirmă revenirea la datele originale
        response = messagebox.askyesno("Confirmare",
                                       "Sigur doriți să reveniți la datele originale? Modificările curente vor fi pierdute.")
        if response:
            # Restaurarea listei originale de medicamente
            self.current_medications = copy.deepcopy(self.original_medications)

            # Actualizarea tabelului
            self.clear_table()
            self.populate_table(self.table, self.current_medications)

    def generate_general_statistics(self):
        """Generează statistici generale despre stocul de medicamente"""
        # Obține medicamentele din sursa curentă
        medications = []
        if self.current_data_source.get() == "XML" and self.processor.xml_data is not None:
            medications = self.processor.get_medications_from_xml()
        elif self.current_data_source.get() == "JSON" and self.processor.json_data is not None:
            medications = self.processor.get_medications_from_json()

        if not medications:
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(tk.END, "Nu există date disponibile pentru statistici.")
            return

        # Calculează statisticile
        total_meds = len(medications)
        total_value = 0
        categories = {}
        producers = {}
        prescription_meds = 0

        for med in medications:
            # Calculează valoarea totală
            try:
                pret_str = med.get('pret', '0').split()[0]
                price = float(pret_str.replace(',', '.'))
                quantity = int(med.get('cantitate', '0'))
                total_value += price * quantity
            except ValueError:
                pass

            # Numără medicamentele pe categorii
            category = med.get('categorie', '')
            if category:
                categories[category] = categories.get(category, 0) + 1

            # Numără medicamentele pe producători
            producer = med.get('producator', '')
            if producer:
                producers[producer] = producers.get(producer, 0) + 1

            # Numără medicamentele cu rețetă
            if med.get('cu_reteta', '') == 'Da':
                prescription_meds += 1

        # Generează textul statisticilor
        stats_text = f"STATISTICI GENERALE:\n"
        stats_text += f"Număr total de medicamente: {total_meds}\n"
        stats_text += f"Valoare totală stoc: {total_value:.2f} RON\n"
        stats_text += f"Medicamente cu rețetă: {prescription_meds} ({(prescription_meds / total_meds * 100):.1f}%)\n"
        stats_text += f"Medicamente fără rețetă: {total_meds - prescription_meds} ({((total_meds - prescription_meds) / total_meds * 100):.1f}%)\n"

        # Afișează statisticile
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, stats_text)

        # Sortarea medicamentelelor după valoare (preț * cantitate) pentru a afișa cele mai valoroase în tabel
        sorted_meds = []
        for med in medications:
            try:
                pret_str = med.get('pret', '0 RON')
                price = float(pret_str.split()[0].replace(',', '.'))
                quantity = int(med.get('cantitate', '0'))
                value = price * quantity
                sorted_meds.append((med, value))
            except ValueError:
                sorted_meds.append((med, 0))

        sorted_meds.sort(key=lambda x: x[1], reverse=True)
        self.stats_text.insert(tk.END, "\nTop 5 medicamente ca valoare totală:\n")
        for med, val in sorted_meds[:5]:
            denumire = med.get('denumire', '')
            pret = med.get('pret', '')
            cant = med.get('cantitate', '')
            self.stats_text.insert(tk.END, f"• {denumire}: {pret} × {cant} = {val:.2f} RON\n")