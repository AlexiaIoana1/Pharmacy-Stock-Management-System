# Pharmacy-Stock-Management-System

This is a desktop application built in Python for managing a pharmacy's inventory. The system is designed to load, parse, and validate medication data from both XML and JSON file formats, using XSD and JSON Schema respectively . It provides a user-friendly interface where users can view the medication stock in a table, add new items, delete existing ones, and perform searches. Key features include the ability to save modifications back to the original files non-destructively (preserving other data sections like categories or inventories) and a reporting function that uses XSLT to transform the XML data into an HTML report .

Features:

- Load medication data from local XML or JSON files.
- Validate data integrity using XSD (for XML) and JSON Schema (for JSON) .
- Full CRUD functionality (Add, Search, Delete) for medication records.
- Non-destructive saving that updates only the medication list while preserving the rest of the file structure.
- Generate and open an HTML report from the XML data using an XSLT transformation .
- View general statistics, including total stock value and top-valued items.

Technologies Used:

- Python 3
- Tkinter (for the graphical user interface)
- xml.etree.ElementTree (for XML parsing) 
- json (for JSON parsing) 
- xmlschema (for XSD validation) 
- jsonschema (for JSON Schema validation) 
- lxml (for XSLT transformations)
