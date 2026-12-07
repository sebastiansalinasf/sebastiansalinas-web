"""Prepara las fotos oficiales de Sebastián Salinas Fuenzalida con metadatos XMP/IPTC
(persona retratada, descripción, crédito, declaración de derechos) para Google Imágenes.
Uso: python3 tools/fotos.py <carpeta_con_originales>"""
import sys, pathlib
from PIL import Image
from xml.sax.saxutils import escape

REPO = pathlib.Path(__file__).resolve().parent.parent
OUT = REPO / 'site' / 'assets'
NAME = 'Sebastián Salinas Fuenzalida'
CREDIT = 'Archivo Sebastián Salinas Fuenzalida'
COPYRIGHT = '© 2026 Sebastián Salinas Fuenzalida'
RIGHTS_URL = 'https://www.sebastiansalinas.cl/prensa/#uso'

# archivo original -> (archivo de salida, recorte (izq, arriba, der, abajo) o None, descripción)
FOTOS = {
    '829d6ffb-image.jpg': ('sebastian-salinas-fuenzalida-abogado.jpg', None, 'Sebastián Salinas Fuenzalida, abogado, socio fundador de Salinas & Cía. Abogados y cofundador y CEO de Dunora. Retrato oficial.'),
    '6ef96e06-image.jpg': ('sebastian-salinas-fuenzalida-perfil.jpg', None, 'Sebastián Salinas Fuenzalida, abogado de empresa y MBA, Santiago de Chile.'),
    '4f339e6e-image.jpg': ('sebastian-salinas-fuenzalida-contacto.jpg', None, 'Sebastián Salinas Fuenzalida, abogado y empresario chileno.'),
    '69f94abf-image.jpg': ('sebastian-salinas-fuenzalida-dunora.jpg', (0, 0, 1080, 1080), 'Sebastián Salinas Fuenzalida, cofundador y CEO de Dunora, el sistema operativo legal para Latinoamérica.'),
    '2a003800-image.jpg': ('sebastian-salinas-fuenzalida-reunion.jpg', (0, 0, 1080, 1120), 'Sebastián Salinas Fuenzalida, socio fundador de Salinas & Cía. Abogados, en reunión de trabajo.'),
    '2d6c5f48-image.jpg': ('sebastian-salinas-fuenzalida-retrato.jpg', None, 'Sebastián Salinas Fuenzalida, abogado, Director Ejecutivo de REGIS Abogados Inmobiliarios. Retrato oficial.'),
}

def xmp(desc):
    d, n, c = escape(desc), escape(NAME), escape(CREDIT)
    return f'''<?xpacket begin="﻿" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/"
 xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/">
<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{n}</rdf:li></rdf:Alt></dc:title>
<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{d}</rdf:li></rdf:Alt></dc:description>
<dc:subject><rdf:Bag><rdf:li>{n}</rdf:li><rdf:li>abogado</rdf:li><rdf:li>Salinas &amp; Cía. Abogados</rdf:li><rdf:li>Dunora</rdf:li><rdf:li>REGIS</rdf:li></rdf:Bag></dc:subject>
<dc:creator><rdf:Seq><rdf:li>{n}</rdf:li></rdf:Seq></dc:creator>
<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">{escape(COPYRIGHT)}</rdf:li></rdf:Alt></dc:rights>
<xmpRights:Marked>True</xmpRights:Marked>
<photoshop:Headline>{n}</photoshop:Headline>
<photoshop:Credit>{c}</photoshop:Credit>
<photoshop:City>Santiago</photoshop:City><photoshop:Country>Chile</photoshop:Country>
<Iptc4xmpExt:PersonInImage><rdf:Bag><rdf:li>{n}</rdf:li></rdf:Bag></Iptc4xmpExt:PersonInImage>
<xmpRights:WebStatement>{RIGHTS_URL}</xmpRights:WebStatement>
</rdf:Description></rdf:RDF></x:xmpmeta>
<?xpacket end="w"?>'''.encode('utf-8')

def main(src):
    src = pathlib.Path(src)
    for f, (out, crop, desc) in FOTOS.items():
        im = Image.open(src / f).convert('RGB')
        if crop: im = im.crop(crop)
        im.save(OUT / out, quality=82, optimize=True, progressive=True, xmp=xmp(desc))
        print(out, im.size, (OUT / out).stat().st_size // 1024, 'KB')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/mnt/user-data/uploads')
