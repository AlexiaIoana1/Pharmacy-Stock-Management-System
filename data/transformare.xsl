<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">
    <xsl:output method="html" indent="yes"/>

    <xsl:template match="/">
        <html>
            <head>
                <title>Evidența Stocului de Medicamente - <xsl:value-of select="farmacie/@nume"/></title>
                <style>
                    body {
                        font-family: Arial, sans-serif;
                        margin: 20px;
                        background-color: #f5f5f5;
                    }
                    h1 {
                        color: #2c3e50;
                        text-align: center;
                        margin-bottom: 30px;
                    }
                    h2 {
                        color: #3498db;
                        margin-top: 30px;
                        padding-bottom: 5px;
                        border-bottom: 1px solid #3498db;
                    }
                    table {
                        width: 100%;
                        border-collapse: collapse;
                        margin-bottom: 20px;
                        background-color: white;
                        box-shadow: 0 0 10px rgba(0,0,0,0.1);
                    }
                    th {
                        background-color: #3498db;
                        color: white;
                        text-align: left;
                        padding: 10px;
                    }
                    td {
                        padding: 8px;
                        border-bottom: 1px solid #ddd;
                    }
                    tr:hover {
                        background-color: #f1f1f1;
                    }
                    .farmacie-info {
                        background-color: white;
                        padding: 15px;
                        border-radius: 5px;
                        box-shadow: 0 0 10px rgba(0,0,0,0.1);
                        margin-bottom: 20px;
                    }
                    .stoc-scazut {
                        color: #e74c3c;
                        font-weight: bold;
                    }
                </style>
            </head>
            <body>
                <h1>Evidența Stocului de Medicamente</h1>

                <div class="farmacie-info">
                    <h2><xsl:value-of select="farmacie/@nume"/></h2>
                    <p><strong>Adresa:</strong> <xsl:value-of select="farmacie/@adresa"/></p>
                </div>

                <!-- Tabel cu Medicamente -->
                <h2>Lista Medicamentelor în Stoc</h2>
                <table>
                    <tr>
                        <th>ID</th>
                        <th>Denumire</th>
                        <th>Producător</th>
                        <th>Formă Farmaceutică</th>
                        <th>Preț</th>
                        <th>Cantitate</th>
                        <th>Data Expirare</th>
                        <th>Lot</th>
                        <th>Categorie</th>
                        <th>Prescripție</th>
                        <th>Furnizor</th>
                    </tr>
                    <xsl:for-each select="farmacie/medicamente/medicament">
                        <xsl:sort select="denumire"/>
                        <xsl:variable name="categ_id" select="@categorie_id"/>
                        <xsl:variable name="furn_id" select="furnizor_id"/>
                        <tr>
                            <td><xsl:value-of select="@id"/></td>
                            <td><xsl:value-of select="denumire"/></td>
                            <td><xsl:value-of select="producator"/></td>
                            <td><xsl:value-of select="forma_farmaceutica"/></td>
                            <td><xsl:value-of select="pret"/> <xsl:value-of select="pret/@moneda"/></td>
                            <td>
                                <xsl:choose>
                                    <xsl:when test="stoc/cantitate &lt; 100">
                                        <span class="stoc-scazut"><xsl:value-of select="stoc/cantitate"/></span>
                                    </xsl:when>
                                    <xsl:otherwise>
                                        <xsl:value-of select="stoc/cantitate"/>
                                    </xsl:otherwise>
                                </xsl:choose>
                            </td>
                            <td>
                                <xsl:value-of select="stoc/data_expirare"/>
                            </td>
                            <td><xsl:value-of select="stoc/lot"/></td>
                            <td>
                                <xsl:value-of select="//categorii/categorie[@id=$categ_id]/@nume"/>
                            </td>
                            <td>
                                <xsl:choose>
                                    <xsl:when test="prescriptie_necesara = 'true'">Da</xsl:when>
                                    <xsl:otherwise>Nu</xsl:otherwise>
                                </xsl:choose>
                            </td>
                            <td>
                                <xsl:value-of select="//furnizori/furnizor[@id=$furn_id]/@nume"/>
                            </td>
                        </tr>
                    </xsl:for-each>
                </table>

                <!-- Tabel cu Categorii -->
                <h2>Categorii de Medicamente</h2>
                <table>
                    <tr>
                        <th>ID</th>
                        <th>Nume</th>
                        <th>Descriere</th>
                        <th>Restricții</th>
                    </tr>
                    <xsl:for-each select="farmacie/categorii/categorie">
                        <tr>
                            <td><xsl:value-of select="@id"/></td>
                            <td><xsl:value-of select="@nume"/></td>
                            <td><xsl:value-of select="descriere"/></td>
                            <td><xsl:value-of select="restrictii"/></td>
                        </tr>
                    </xsl:for-each>
                </table>

                <!-- Tabel cu Furnizori -->
                <h2>Furnizori</h2>
                <table>
                    <tr>
                        <th>ID</th>
                        <th>Nume</th>
                        <th>Țara</th>
                        <th>Telefon</th>
                        <th>Email</th>
                        <th>Adresa</th>
                        <th>Rating</th>
                    </tr>
                    <xsl:for-each select="farmacie/furnizori/furnizor">
                        <tr>
                            <td><xsl:value-of select="@id"/></td>
                            <td><xsl:value-of select="@nume"/></td>
                            <td><xsl:value-of select="@tara"/></td>
                            <td><xsl:value-of select="contact/telefon"/></td>
                            <td><xsl:value-of select="contact/email"/></td>
                            <td><xsl:value-of select="contact/adresa"/></td>
                            <td><xsl:value-of select="rating"/></td>
                        </tr>
                    </xsl:for-each>
                </table>

                <!-- Tabel cu Inventare -->
                <h2>Inventare Recente</h2>
                <xsl:for-each select="farmacie/inventare/inventar">
                    <h3>Inventar <xsl:value-of select="@id"/> - Data: <xsl:value-of select="@data"/></h3>
                    <p><strong>Responsabil:</strong> <xsl:value-of select="@responsabil"/></p>
                    <table>
                        <tr>
                            <th>ID Medicament</th>
                            <th>Denumire</th>
                            <th>Cantitate Fizică</th>
                            <th>Cantitate Sistem</th>
                            <th>Diferența</th>
                            <th>Observații</th>
                        </tr>
                        <xsl:for-each select="medicament_verificat">
                            <xsl:variable name="med_id" select="@id"/>
                            <tr>
                                <td><xsl:value-of select="@id"/></td>
                                <td><xsl:value-of select="//medicamente/medicament[@id=$med_id]/denumire"/></td>
                                <td><xsl:value-of select="cantitate_fizica"/></td>
                                <td><xsl:value-of select="cantitate_sistem"/></td>
                                <td><xsl:value-of select="diferenta"/></td>
                                <td><xsl:value-of select="observatii"/></td>
                            </tr>
                        </xsl:for-each>
                    </table>
                </xsl:for-each>

            </body>
        </html>
    </xsl:template>
</xsl:stylesheet>