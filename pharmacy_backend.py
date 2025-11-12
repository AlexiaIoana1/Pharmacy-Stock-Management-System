import json
import xml.etree.ElementTree as ET
import xmlschema
import jsonschema


class PharmacyDataProcessor:
    """Clasa pentru procesarea datelor XML și JSON ale farmaciei"""

    def __init__(self):
        self.xml_data = None
        self.json_data = None
        self.xml_valid = False
        self.json_valid = False
        self.xml_validation_message = ""
        self.json_validation_message = ""

    def load_xml(self, file_path):
        """Încarcă și procesează un fișier XML cu date despre medicamente"""
        try:
            # Parsare XML
            tree = ET.parse(file_path)
            self.xml_data = tree.getroot()
            return True, "Fișierul XML a fost încărcat cu succes."
        except Exception as e:
            self.xml_data = None
            return False, f"Eroare la încărcarea fișierului XML: {str(e)}"

    def load_json(self, file_path):
        """Încarcă și procesează un fișier JSON cu date despre medicamente"""
        try:
            # Încărcare JSON
            with open(file_path, 'r', encoding='utf-8') as f:
                self.json_data = json.load(f)
            return True, "Fișierul JSON a fost încărcat cu succes."
        except Exception as e:
            self.json_data = None
            return False, f"Eroare la încărcarea fișierului JSON: {str(e)}"

    def validate_xml_with_xsd(self, xml_path, xsd_path):
        """Validează un fișier XML folosind o schemă XSD"""
        try:
            schema = xmlschema.XMLSchema(xsd_path)
            # Validare XML
            is_valid = schema.is_valid(xml_path)
            if is_valid:
                self.xml_valid = True
                self.xml_validation_message = "Fișierul XML este valid conform schemei XSD."
                return True, self.xml_validation_message
            else:
                self.xml_valid = False
                try:
                    schema.validate(xml_path)
                except Exception as validation_error:
                    self.xml_validation_message = f"Eroare de validare XML: {str(validation_error)}"
                return False, self.xml_validation_message
        except Exception as e:
            self.xml_valid = False
            self.xml_validation_message = f"Eroare la validarea XML: {str(e)}"
            return False, self.xml_validation_message

    def validate_json_with_schema(self, json_path, schema_path):
        """Validează un fișier JSON folosind o schemă JSON"""
        try:
            # Se încarcă schema și documentul JSON
            with open(schema_path, 'r', encoding='utf-8') as schema_file:
                schema = json.load(schema_file)

            with open(json_path, 'r', encoding='utf-8') as json_file:
                data = json.load(json_file)

            # Validare JSON
            jsonschema.validate(instance=data, schema=schema)
            self.json_valid = True
            self.json_validation_message = "Fișierul JSON este valid conform schemei."
            return True, self.json_validation_message
        except jsonschema.exceptions.ValidationError as e:
            self.json_valid = False
            self.json_validation_message = f"Eroare de validare JSON: {str(e)}"
            return False, self.json_validation_message
        except Exception as e:
            self.json_valid = False
            self.json_validation_message = f"Eroare la validarea JSON: {str(e)}"
            return False, self.json_validation_message

    def get_medications_from_xml(self):
        """Extrage medicamentele din documentul XML încărcat"""
        if self.xml_data is None:
            return []

        medications = []

        furnizori = {
            f.get('id'): f.get('nume')
            for f in self.xml_data.findall(".//furnizor")
        }

        # Căutăm elementele medicament în XML
        for med in self.xml_data.findall(".//medicament"):
            stoc_elem = med.find('stoc')
            pret_elem = med.find('pret')

            medication = {
                'cod': med.get('id', ''),
                'denumire': self._get_element_text(med, 'denumire'),
                'categorie': med.get('categorie_id', ''),
                'producator': self._get_element_text(med, 'producator'),
                'pret': f"{pret_elem.text} {pret_elem.get('moneda')}" if pret_elem is not None else '',
                'cantitate': self._get_element_text(stoc_elem, 'cantitate') if stoc_elem is not None else '',
                'lot': self._get_element_text(stoc_elem, 'lot') if stoc_elem is not None else '',
                'data_expirare': self._get_element_text(stoc_elem, 'data_expirare') if stoc_elem is not None else '',
                'cu_reteta': 'Da' if self._get_element_text(med, 'prescriptie_necesara') == 'true' else 'Nu',
                'forma': self._get_element_text(med, 'forma_farmaceutica'),
                'furnizor': furnizori.get(self._get_element_text(med, 'furnizor_id'), '')
            }
            medications.append(medication)

        return medications

    def get_medications_from_json(self):
        """Extrage medicamentele din documentul JSON încărcat"""
        if self.json_data is None:
            return []

        medications = []

        try:
            # Se extrag medicamentele din structura JSON
            meds_list = self.json_data.get('farmacie', {}).get('medicamente', [])
            furnizori_list = self.json_data.get('farmacie', {}).get('furnizori', [])
            furnizori = {f['id']: f['nume'] for f in furnizori_list}
            categorii = {cat['id']: cat['nume'] for cat in self.json_data.get('farmacie', {}).get('categorii', [])}

            for med in meds_list:
                medication = {
                    'cod': med.get('id', ''),
                    'denumire': med.get('denumire', ''),
                    'categorie': categorii.get(med.get('categorie_id', ''), med.get('categorie_id', '')),
                    'producator': med.get('producator', ''),
                    'pret': f"{med.get('pret', {}).get('valoare', '')} {med.get('pret', {}).get('moneda', 'RON')}",
                    'cantitate': str(med.get('stoc', {}).get('cantitate', '')),
                    'lot': med.get('stoc', {}).get('lot', ''),
                    'data_expirare': med.get('stoc', {}).get('data_expirare', ''),
                    'cu_reteta': 'Da' if med.get('prescriptie_necesara', False) else 'Nu',
                    'forma': med.get('forma_farmaceutica', ''),
                    'furnizor': furnizori.get(med.get('furnizor_id', ''), '')
                }
                medications.append(medication)
        except Exception as e:
            print(f"Eroare la extragerea medicamentelor din JSON: {str(e)}")

        return medications

    def _get_element_text(self, parent, tag_name):
        """Extrage textul dintr-un element XML"""
        element = parent.find(tag_name)
        if element is not None and element.text:
            return element.text
        return ''

def filter_medications_by_category(medications, category):
    """Filtrează medicamentele după categorie"""
    if not category:
        return medications
    return [med for med in medications if med['categorie'].lower() == category.lower()]


def get_low_stock_medications(medications, threshold=10):
    """Identifică medicamentele cu stoc sub un anumit prag"""
    result = []

    for med in medications:
        try:
            quantity = int(med['cantitate'])
            if quantity <= threshold:
                result.append(med)
        except ValueError:
            # Se ignoră dacă, cantitatea nu e un nr valid
            pass

    return result

