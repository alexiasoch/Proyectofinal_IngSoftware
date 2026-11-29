"""Genera 50 casos FICTICIOS para probar y demostrar LexBellaDoc.

Todo es inventado: personas, empresas, financieras, direcciones y montos. Ninguna
persona ni empresa real está representada. Las narrativas se escriben como notas de
hechos (no como argumentos legales) para que el modelo las adapte a la carta.

Uso, desde src/:   python -m datos_demo.generar_casos
Es determinista: con la misma semilla produce siempre el mismo archivo.
"""
import random
import unicodedata
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

SEMILLA = 2026
HOY = date(2026, 11, 28)
SALIDA = Path(__file__).with_name("casos_ficticios.xlsx")

NOMBRES = [
    "María", "Guadalupe", "Rosa", "Carmen", "Patricia", "Linda", "Susan", "Denise", "Teresa", "Yolanda",
    "Gloria", "Beatriz", "Alma", "Irene", "Norma", "Evelyn", "Sandra", "Diane", "Karen", "Marisol",
    "José", "Luis", "Carlos", "Miguel", "Roberto", "Jorge", "Ramón", "Héctor", "Antonio", "Francisco",
    "Daniel", "Raymond", "Gary", "Leonard", "Walter", "Dennis", "Ernesto", "Alfredo", "Manuel", "Rodolfo",
]
APELLIDOS = [
    "Ramírez", "Hernández", "Torres", "Flores", "Gómez", "Morales", "Ortega", "Castillo", "Vargas", "Mendoza",
    "Reyes", "Salazar", "Navarro", "Cruz", "Delgado", "Guerrero", "Ibarra", "Lara", "Medina", "Núñez",
    "Pacheco", "Quintero", "Rangel", "Sandoval", "Trujillo", "Valdez", "Yáñez", "Zamora", "Bennett", "Caldwell",
    "Hutchins", "Kowalski", "Lindgren", "Maddox", "Novak", "Prescott", "Whitaker", "Aguilar", "Bautista", "Camacho",
    "Duarte", "Escobar", "Fuentes", "Galindo", "Huerta", "Iglesias", "Jiménez", "Luna", "Macías", "Nava",
    "Orozco", "Paredes", "Rosales", "Solís", "Tapia", "Urrutia",
]
CIUDADES = {
    "CA": ["Riverside", "Fontana", "San Bernardino", "Moreno Valley", "Ontario", "Fresno", "Bakersfield",
           "Sacramento", "Stockton", "Chino Hills", "Modesto", "Visalia", "Palmdale", "Santa Ana", "Long Beach"],
    "AZ": ["Phoenix", "Tucson", "Mesa", "Chandler", "Glendale", "Tempe", "Scottsdale"],
    "TX": ["San Antonio", "Austin", "Houston", "Dallas", "Fort Worth", "El Paso", "Round Rock"],
}
FINANCIERAS = [
    "BrightPath Lending, LLC", "Meridian Solar Credit, LLC", "Harvest Home Finance, N.A.",
    "ClearRate Financial, LLC", "NorthStar Home Lending, LLC",
]
VENDEDORES = ["Kyle", "Brandon", "Jessica", "Tyler", "Marcus", "Ashley", "Derek", "Nicole", "Cody", "Vanessa"]

# Ciudades de los clientes, cercanas a la oficina de cada empresa.
CIUDADES_POR_EMPRESA = {
    "Sol Brillante Energy, Inc.": ["Riverside", "Moreno Valley", "Fontana", "Ontario", "San Bernardino"],
    "Pacific Ridge Solar, LLC": ["San Diego", "Chula Vista", "Escondido", "Oceanside", "El Cajon"],
    "Golden Valley Power Partners, Inc.": ["Fresno", "Visalia", "Clovis", "Madera", "Selma"],
    "BlueSky Home Energy, Inc.": ["Fontana", "Ontario", "Chino Hills", "Rancho Cucamonga", "Upland"],
    "Inland Empire Solar Group, LLC": ["San Bernardino", "Fontana", "Highland", "Redlands", "Rialto"],
    "Citrus Grove Renewables, Inc.": ["Sacramento", "Stockton", "Modesto", "Elk Grove", "Roseville"],
    "Evergreen Roof & Solar, Inc.": ["Bakersfield", "Delano", "Wasco", "Tehachapi"],
    "Westside Clean Power, Inc.": ["Long Beach", "Santa Ana", "Anaheim", "Lakewood", "Torrance"],
    "SunPath Residential, LLC": ["Phoenix", "Glendale", "Peoria", "Scottsdale"],
    "Saguaro Solar Solutions, LLC": ["Tucson", "Marana", "Oro Valley", "Sahuarita"],
    "Copper State Energy Co.": ["Mesa", "Chandler", "Gilbert", "Tempe"],
    "Lone Star Sun Systems, Inc.": ["San Antonio", "New Braunfels", "Schertz", "Universal City"],
    "Bluebonnet Solar Partners, LLC": ["Austin", "Round Rock", "Pflugerville", "Cedar Park"],
    "Brazos Home Power, LLC": ["Houston", "Katy", "Pasadena", "Sugar Land"],
    "CoolBreeze Heating & Air, Inc.": ["Corona", "Riverside", "Norco", "Eastvale"],
    "Desert Comfort Air, LLC": ["Glendale", "Peoria", "Surprise", "Phoenix"],
    "ClearView Windows & Doors, Inc.": ["Ontario", "Chino", "Fontana", "Upland"],
    "Lone Star Door & Window Works, LLC": ["Dallas", "Irving", "Garland", "Plano"],
    "Summit Home Repair Pros, Inc.": ["Anaheim", "Fullerton", "Orange", "Garden Grove"],
    "Alamo Roofing & Remodel, LLC": ["San Antonio", "Converse", "Live Oak", "Schertz"],
}

# (nombre, dirección, estado, tipo)
EMPRESAS = [
    ("Sol Brillante Energy, Inc.", "4120 Calle del Sol, Suite 210, Riverside, CA 92503", "CA", "solar"),
    ("Pacific Ridge Solar, LLC", "880 Harborline Drive, Suite 300, San Diego, CA 92101", "CA", "solar"),
    ("Golden Valley Power Partners, Inc.", "2255 Orchard Commons Way, Fresno, CA 93721", "CA", "solar"),
    ("BlueSky Home Energy, Inc.", "15600 Foothill Corporate Plaza, Suite 150, Rancho Cucamonga, CA 91730", "CA", "solar"),
    ("Inland Empire Solar Group, LLC", "3301 Mission Ridge Road, Suite B, San Bernardino, CA 92408", "CA", "solar"),
    ("Citrus Grove Renewables, Inc.", "701 Vine Crest Avenue, Suite 400, Sacramento, CA 95814", "CA", "solar"),
    ("Evergreen Roof & Solar, Inc.", "1290 Pine Terrace Road, Suite 100, Bakersfield, CA 93301", "CA", "solar"),
    ("Westside Clean Power, Inc.", "5800 Ocean Park Way, Suite 220, Long Beach, CA 90802", "CA", "solar"),
    ("SunPath Residential, LLC", "9400 N. Desert Bloom Blvd., Suite 120, Phoenix, AZ 85021", "AZ", "solar"),
    ("Saguaro Solar Solutions, LLC", "1750 E. Palo Verde Lane, Suite 205, Tucson, AZ 85712", "AZ", "solar"),
    ("Copper State Energy Co.", "3820 W. Ironwood Drive, Suite 500, Mesa, AZ 85201", "AZ", "solar"),
    ("Lone Star Sun Systems, Inc.", "6600 Prairie Wind Road, Suite 310, San Antonio, TX 78216", "TX", "solar"),
    ("Bluebonnet Solar Partners, LLC", "2100 Cedar Bend Parkway, Suite 180, Austin, TX 78758", "TX", "solar"),
    ("Brazos Home Power, LLC", "4455 Riverbend Corporate Drive, Suite 600, Houston, TX 77056", "TX", "solar"),
    ("CoolBreeze Heating & Air, Inc.", "3110 Valencia Industrial Way, Corona, CA 92879", "CA", "hvac"),
    ("Desert Comfort Air, LLC", "2900 N. Sunrise Court, Suite 12, Glendale, AZ 85301", "AZ", "hvac"),
    ("ClearView Windows & Doors, Inc.", "7700 Arroyo Seco Road, Suite 8, Ontario, CA 91761", "CA", "ventanas"),
    ("Lone Star Door & Window Works, LLC", "3500 Mesquite Trail, Dallas, TX 75207", "TX", "ventanas"),
    ("Summit Home Repair Pros, Inc.", "450 Redwood Commons Lane, Suite 6, Anaheim, CA 92805", "CA", "techo"),
    ("Alamo Roofing & Remodel, LLC", "1818 Pecan Hollow Drive, San Antonio, TX 78212", "TX", "techo"),
]

# (clave, cantidad, tipo de empresa)
ESCENARIOS = [
    ("ahorro", 5, "solar"), ("credito", 5, "solar"), ("tarifa", 5, "solar"), ("sin_activar", 5, "solar"),
    ("goteras", 4, "solar"), ("permiso", 4, "solar"), ("firma", 4, "solar"), ("espanol", 4, "solar"),
    ("produccion", 4, "solar"), ("bateria", 3, "solar"), ("sin_aviso", 3, "solar"),
    ("hvac", 2, "hvac"), ("ventanas", 1, "ventanas"), ("techo", 1, "techo"),
]


def art(kw) -> str:
    """Artículo inglés para '8.4 kW' (an) o '9.3 kW' (a)."""
    return "an" if str(kw).startswith(("8", "11", "18")) else "a"


def sin_acentos(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def f(d: date) -> str:
    return f"{d:%B} {d.day}, {d.year}"


def m(x) -> str:
    return f"${x:,.0f}"


def cuota(prestamo, apr, anios):
    r, n = apr / 1200, anios * 12
    return round(prestamo * r / (1 - (1 + r) ** -n))


def contexto(rng, estado, empresa, clave):
    d = {"estado": estado, "empresa": empresa, "ciudad": rng.choice(CIUDADES_POR_EMPRESA[empresa])}
    desde, hasta = (date(2025, 1, 15), date(2025, 8, 31)) if clave == "credito" else (date(2025, 2, 1), date(2026, 4, 30))
    venta = desde + timedelta(days=rng.randrange((hasta - desde).days))
    inst = venta + timedelta(days=rng.randrange(40, 80))
    llamada = inst + timedelta(days=rng.randrange(20, 60))
    d.update(venta=f(venta), inst=f(inst), llamada=f(llamada), correo=f(llamada + timedelta(days=rng.randrange(5, 16))),
             mes_inst=f"{inst:%B %Y}", mes_venta=f"{venta:%B %Y}")
    meses_inst = max(1, (HOY - inst).days // 30)
    inicio_pago = inst + timedelta(days=rng.randrange(55, 76))
    d["meses_inst"] = meses_inst
    d["inicio_pago"] = f(inicio_pago)
    d["kw"] = round(rng.uniform(6.2, 14.8), 1)
    d["precio"] = rng.randrange(36000, 92000, 10)
    d["plazo"] = rng.choice([20, 25])
    if clave in ("hvac", "ventanas", "techo"):  # trabajos más pequeños y plazos más cortos
        d["precio"] = {"hvac": rng.randrange(8500, 19500, 50), "ventanas": rng.randrange(7000, 16500, 50),
                       "techo": rng.randrange(9500, 26000, 50)}[clave]
        d["plazo"] = rng.choice([10, 12, 15])
    d["prestamo"] = d["precio"]
    d["apr"] = rng.choice([2.99, 3.99, 4.99, 5.99])
    d["cuota"] = cuota(d["prestamo"], d["apr"], d["plazo"])
    d["pagado"] = d["cuota"] * max(1, (HOY - inicio_pago).days // 30)
    d["n_pagos"] = max(1, (HOY - inicio_pago).days // 30)
    d["financiera"] = rng.choice(FINANCIERAS)
    d["antes"] = rng.randrange(210, 520, 5)
    d["prometido"] = rng.choice([0, 10, 15, 20, 25])
    d["despues"] = rng.randrange(95, 260, 5)
    d["cuota_prometida"] = max(60, d["cuota"] - rng.randrange(40, 120, 5))
    d["cuota_alta"] = round(d["cuota"] * rng.uniform(1.25, 1.4))
    d["efectivo"] = round(d["precio"] * rng.uniform(0.78, 0.86), -1)
    d["dif"] = d["precio"] - d["efectivo"]
    d["pct_dif"] = round(d["dif"] / d["precio"] * 100)
    d["est"] = round(d["kw"] * rng.uniform(1350, 1700), -2)
    d["act"] = round(d["est"] * rng.uniform(0.52, 0.68), -2)
    d["pct_prod"] = round(d["act"] / d["est"] * 100)
    d["reparacion"] = rng.randrange(900, 6500, 50)
    d["deposito"] = rng.randrange(1500, 5000, 100)
    d["extra"] = rng.randrange(1200, 4800, 100)
    d["vendedor"] = rng.choice(VENDEDORES)
    d["k"] = rng.randrange(4, 10)
    d["k2"] = rng.randrange(2, 7)
    d["mins"] = rng.choice([25, 30, 35, 40, 45])
    d["edad"] = rng.randrange(71, 87)
    d["anios"] = rng.randrange(18, 46)
    d["pariente"] = rng.choice(["daughter", "son", "granddaughter", "neighbor"])
    d["cuarto"] = rng.choice(["living room", "primary bedroom", "hallway", "kitchen", "guest bedroom"])
    d["techo_tipo"] = rng.choice(["concrete tile", "composition shingle", "clay tile"])
    d["n_dañadas"] = rng.randrange(6, 31)
    d["seer"] = rng.choice([18, 20, 21])
    d["seer_real"] = rng.choice([13.4, 14, 14.3, 15])
    d["n_ventanas"] = rng.randrange(8, 17)
    d["n_mal"] = rng.randrange(2, 5)
    d["servicio"] = rng.randrange(250, 900, 10)
    return d


# ----------------------------------------------------------------- Narrativas

def n_ahorro(c, d):
    return (f"Client {c} signed a contract with {d['empresa']} on {d['venta']} for {art(d['kw'])} {d['kw']} kW solar system priced at {m(d['precio'])}, "
            f"financed through {d['financiera']} ({m(d['prestamo'])} at {d['apr']}% APR over {d['plazo']} years). During the in-home presentation in {d['ciudad']}, "
            f"{d['estado']}, the salesperson ({d['vendedor']}) told Client that the electric bill, which averaged {m(d['antes'])} a month, would drop to about {m(d['prometido'])} "
            f"and that the loan payment would be lower than what Client was already paying the utility.\n\n"
            f"The system was installed in {d['mes_inst']}. Since then the electric bill has stayed around {m(d['despues'])} a month and Client also pays {m(d['cuota'])} a month on the loan, "
            f"so total monthly costs went up. Client has paid {m(d['pagado'])} on the loan so far. Client called {d['empresa']} on {d['llamada']} and wrote on {d['correo']}; "
            f"the company said production \"takes time to level out\" and offered no remedy.")


def n_credito(c, d):
    return (f"On {d['venta']}, a {d['empresa']} salesperson ({d['vendedor']}) visited the home of Client {c} in {d['ciudad']}, {d['estado']}, and sold {art(d['kw'])} {d['kw']} kW solar system for {m(d['precio'])}, "
            f"financed through {d['financiera']} ({d['apr']}% APR, {d['plazo']} years). The salesperson said the federal tax credit, about 30% of the price, would arrive as a check "
            f"a few weeks after installation and that Client could use it to pay down the loan. Client was not told that the monthly payment would increase if the credit was not applied to the principal within 18 months.\n\n"
            f"The system was installed in {d['mes_inst']}. When Client asked {d['empresa']} about the check on {d['llamada']}, the company said no check was coming and that Client had to claim the credit on Client's own tax return. "
            f"The monthly payment then rose from {m(d['cuota'])} to {m(d['cuota_alta'])}. Client has paid {m(d['pagado'])} on the loan.")


def n_tarifa(c, d):
    return (f"Client {c} signed a contract with {d['empresa']} on {d['venta']} for {art(d['kw'])} {d['kw']} kW solar system in {d['ciudad']}, {d['estado']}. The salesperson ({d['vendedor']}) quoted a cash price of {m(d['efectivo'])} "
            f"and said the financed price would be the same, at {d['apr']}% APR. The {d['financiera']} loan paperwork shows an amount financed of {m(d['prestamo'])}, which is {m(d['dif'])} more than the cash quote. "
            f"No one explained the difference, and the paperwork lists no program fee or dealer fee.\n\n"
            f"After installation in {d['mes_inst']}, Client learned from a neighbor who paid cash to the same company that the cash price was about {d['pct_dif']}% lower. "
            f"Client asked {d['empresa']} on {d['llamada']} to explain the extra {m(d['dif'])} and has received no written answer. Client has made {d['n_pagos']} loan payments of {m(d['cuota'])}.")


def n_sin_activar(c, d):
    return (f"{d['empresa']} installed {art(d['kw'])} {d['kw']} kW solar system at the home of Client {c} in {d['ciudad']}, {d['estado']}, in {d['mes_inst']}, under a contract signed {d['venta']} and financed by {d['financiera']}. "
            f"The company told Client the system would be turned on within two to three weeks. As of November 2026, about {d['meses_inst']} months later, the utility has not granted permission to operate and the system has never produced power. "
            f"The company's last message, on {d['llamada']}, said it was \"waiting on the utility.\"\n\n"
            f"Loan payments of {m(d['cuota'])} a month began on {d['inicio_pago']}, and Client has paid {m(d['pagado'])} while still paying utility bills of about {m(d['antes'])} a month. "
            f"Client has called {d['empresa']} {d['k']} times and sent {d['k2']} emails without receiving an activation date.")


def n_goteras(c, d):
    return (f"Client {c} signed a contract on {d['venta']} for {art(d['kw'])} {d['kw']} kW roof-mounted solar system from {d['empresa']}, financed through {d['financiera']} ({m(d['prestamo'])} at {d['apr']}% APR). "
            f"The crew worked on the {d['techo_tipo']} roof of Client's home in {d['ciudad']}, {d['estado']}, in {d['mes_inst']}. After the first rain, water stains appeared on the ceiling of the {d['cuarto']}. "
            f"A roofer hired by Client found that several roof penetrations for the mounting hardware were not sealed and that {d['n_dañadas']} pieces of roofing were cracked.\n\n"
            f"{d['empresa']} sent a technician once, on {d['llamada']}, who applied sealant and left; the leak returned after the next rain. Client paid {m(d['reparacion'])} for an independent inspection and temporary repairs "
            f"and has photos and the inspection report. Client has paid {m(d['pagado'])} on the loan while the damage continues.")


def n_permiso(c, d):
    return (f"Client {c} contracted with {d['empresa']} on {d['venta']} for {art(d['kw'])} {d['kw']} kW solar system financed by {d['financiera']}. The company installed the system in {d['mes_inst']} at Client's home in {d['ciudad']}, {d['estado']}, "
            f"and the lender released the full {m(d['prestamo'])} to the company. On {d['llamada']}, when Client asked for the final inspection approval for a refinancing application, "
            f"the city building department's online record showed that the permit had been opened but never finaled: no inspection was recorded and the permit remained open.\n\n"
            f"Client never received final inspection paperwork. Office staff at {d['empresa']} said the inspection \"was probably done\" and promised to send the paperwork, but nothing arrived. "
            f"The system is on and producing power, but Client has no proof that it passed inspection. Client has paid {m(d['pagado'])} on the loan.")


def n_firma(c, d):
    return (f"Client {c}, {d['edad']} years old, has owned a home in {d['ciudad']}, {d['estado']}, for about {d['anios']} years and does not own a computer or use email. On {d['venta']}, a {d['empresa']} salesperson ({d['vendedor']}) "
            f"visited Client's home and had Client sign on the salesperson's tablet, which Client understood was approval for a free roof inspection. Client received no paper copy of any contract.\n\n"
            f"Weeks later {d['financiera']} began sending letters about a {m(d['prestamo'])} solar loan at {d['apr']}% APR, and {art(d['kw'])} {d['kw']} kW system was installed in {d['mes_inst']}. "
            f"The email address on the loan documents is one Client does not recognize and cannot access. A call from the lender that Client recalls as a \"welcome call\" was answered with \"yes\" and \"no\" "
            f"while the salesperson pointed to handwritten marks on a brochure. Client's {d['pariente']} learned of the loan when the first bill arrived. Client has paid {m(d['pagado'])} so far.")


def n_espanol(c, d):
    return (f"The entire sales presentation on {d['venta']} at the home of Client {c} in {d['ciudad']}, {d['estado']}, was in Spanish. The {d['empresa']} salesperson ({d['vendedor']}) spoke only Spanish with Client and Client's spouse, "
            f"quoted a price of {m(d['precio'])}, said the monthly payment would be about {m(d['cuota_prometida'])}, and said an \"incentive check\" would pay off a large part of the loan.\n\n"
            f"The contract and the {d['financiera']} loan documents were presented in English on a tablet. No Spanish translation was provided, and Client does not read English. Client was not given a written notice of the right to cancel in Spanish. "
            f"The {d['kw']} kW system was installed in {d['mes_inst']}. When the first bill arrived, Client learned the payment was {m(d['cuota'])}, not {m(d['cuota_prometida'])}. Client has paid {m(d['pagado'])}.")


def n_produccion(c, d):
    return (f"{d['empresa']} sold Client {c} {art(d['kw'])} {d['kw']} kW solar system on {d['venta']} for the home in {d['ciudad']}, {d['estado']}, and said it would produce about {d['est']:,.0f} kWh a year and cover nearly all of Client's electricity use. "
            f"The system was installed in {d['mes_inst']} and financed through {d['financiera']} ({m(d['prestamo'])}).\n\n"
            f"Since activation, the monitoring app shows annual production tracking at about {d['act']:,.0f} kWh, roughly {d['pct_prod']}% of the promised figure, and Client's utility bills remain near {m(d['despues'])} a month. "
            f"Client asked {d['empresa']} to inspect the system on {d['llamada']}; a technician came once, cleaned the panels, and said the system was \"working as designed.\" The contract has no production guarantee, "
            f"but the sales proposal Client received shows the {d['est']:,.0f} kWh estimate. Client has paid {m(d['pagado'])} on the loan.")


def n_bateria(c, d):
    return (f"Client {c} signed a contract with {d['empresa']} on {d['venta']} for {art(d['kw'])} {d['kw']} kW solar system plus a home battery at a total price of {m(d['precio'])}, financed through {d['financiera']}. "
            f"The panels were installed at Client's home in {d['ciudad']}, {d['estado']}, in {d['mes_inst']}, but the battery was never installed. The company first said the battery was backordered, then that it was \"waiting on a part,\" "
            f"and has given no installation date in about {d['meses_inst']} months.\n\n"
            f"The lender funded the full {m(d['prestamo'])}, which includes the battery, and Client's {m(d['cuota'])} monthly payment includes its cost. Client had no backup power during a neighborhood outage. "
            f"Client has called and emailed {d['empresa']} {d['k']} times; the last response, on {d['llamada']}, said someone would \"follow up.\" Client has paid {m(d['pagado'])}.")


def n_sin_aviso(c, d):
    return (f"A {d['empresa']} salesperson ({d['vendedor']}) knocked on the door of Client {c} in {d['ciudad']}, {d['estado']}, on {d['venta']} and presented a solar offer. The whole visit, including signing, lasted about {d['mins']} minutes. "
            f"Client signed on the salesperson's tablet at the kitchen table, was given no paper contract or notice of the right to cancel, and was told the offer \"expires tonight.\" The {d['financiera']} loan for {m(d['prestamo'])} was approved the same day.\n\n"
            f"The {d['kw']} kW system was installed in {d['mes_inst']}. Client later reviewed the emailed documents and found a price of {m(d['precio'])}, a {d['apr']}% APR and a {d['plazo']}-year term, which Client does not recall being discussed. "
            f"Client wants to cancel, but {d['empresa']} says the cancellation period has passed. Client has paid {m(d['pagado'])}.")


def n_hvac(c, d):
    return (f"On {d['venta']}, a {d['empresa']} representative visited the home of Client {c} in {d['ciudad']}, {d['estado']}, and sold a central air conditioning and furnace system for {m(d['precio'])}, "
            f"financed through {d['financiera']} at {d['apr']}% APR over {d['plazo']} years. The representative said the unit was a {d['seer']} SEER2 model that would cut cooling costs by about 40%.\n\n"
            f"The installed unit's data plate shows a {d['seer_real']} SEER2 rating. Summer electric bills have stayed near {m(d['despues'] + 100)} a month. The system has also failed twice, and {d['empresa']} charged {m(d['servicio'])} "
            f"for service calls despite the warranty described at the sale. Client asked the company on {d['llamada']} to replace the unit with the model sold and has had no answer. Client has paid {m(d['pagado'])}.")


def n_ventanas(c, d):
    return (f"Client {c} agreed on {d['venta']} to replace {d['n_ventanas']} windows and a sliding door with {d['empresa']} for {m(d['precio'])}, financed through {d['financiera']}. The salesperson ({d['vendedor']}) said the windows were energy-efficient "
            f"and that installation would take two days and include interior trim and paint touch-ups at Client's home in {d['ciudad']}, {d['estado']}.\n\n"
            f"The crew finished in {d['mes_inst']}. At least {d['n_mal']} windows do not close fully, there are gaps around the frames, and water entered around two windows during the first heavy rain, damaging drywall and flooring. "
            f"Trim and paint were never completed. {d['empresa']} came once, took photos, and said the problems were \"normal settling.\" Client has a written repair estimate of {m(d['reparacion'])} from an independent contractor "
            f"and has paid {m(d['pagado'])} on the loan.")


def n_techo(c, d):
    return (f"{d['empresa']} contracted on {d['venta']} to replace the roof of Client {c} in {d['ciudad']}, {d['estado']}, for {m(d['precio'])}, with financing through {d['financiera']}. "
            f"The company collected a {m(d['deposito'])} deposit, started work in {d['mes_inst']}, and left the job after removing the old roofing from part of the house. The exposed section was covered with tarps that blew off in the next storm, "
            f"and rain damaged the ceilings of two rooms.\n\n"
            f"Weeks later the company returned, finished the roof, and billed Client an additional {m(d['extra'])} for \"unforeseen decking repairs\" that are not in the contract. The new roof leaks near the chimney. "
            f"Client has repair estimates of {m(d['reparacion'])}, photos of the tarp damage, and all text messages with the company. Client has paid {m(d['pagado'])} on the loan.")


NARRATIVAS = {
    "ahorro": n_ahorro, "credito": n_credito, "tarifa": n_tarifa, "sin_activar": n_sin_activar, "goteras": n_goteras,
    "permiso": n_permiso, "firma": n_firma, "espanol": n_espanol, "produccion": n_produccion, "bateria": n_bateria,
    "sin_aviso": n_sin_aviso, "hvac": n_hvac, "ventanas": n_ventanas, "techo": n_techo,
}


def construir():
    rng = random.Random(SEMILLA)
    plan = [(clave, tipo) for clave, n, tipo in ESCENARIOS for _ in range(n)]
    rng.shuffle(plan)
    apellidos = rng.sample(APELLIDOS, len(plan))
    filas = []
    for i, ((clave, tipo), apellido) in enumerate(zip(plan, apellidos), start=1):
        if tipo == "solar":
            estado = rng.choices(["CA", "AZ", "TX"], [64, 20, 16])[0]
            empresa = rng.choice([e for e in EMPRESAS if e[3] == "solar" and e[2] == estado])
        else:
            empresa = rng.choice([e for e in EMPRESAS if e[3] == tipo])
            estado = empresa[2]
        cliente = f"{rng.choice(NOMBRES)} {apellido}"
        d = contexto(rng, estado, empresa[0], clave)
        filas.append((f"DEMO-{i:03d}-{sin_acentos(apellido)}", cliente, NARRATIVAS[clave](cliente, d), empresa[0], empresa[1]))
    return filas


def guardar(filas, ruta=SALIDA):
    libro = Workbook()
    hoja = libro.active
    hoja.title = "Casos"
    encabezados = ["Expediente", "Cliente", "Narrativa de los hechos", "Compañía demandada", "Dirección de la compañía"]
    hoja.append(encabezados)
    for fila in filas:
        hoja.append(list(fila))
    relleno = PatternFill("solid", fgColor="1C2430")
    for celda in hoja[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = relleno
        celda.alignment = Alignment(vertical="center")
    for col, ancho in zip("ABCDE", (20, 24, 110, 34, 56)):
        hoja.column_dimensions[col].width = ancho
    for fila in hoja.iter_rows(min_row=2):
        for celda in fila:
            celda.alignment = Alignment(wrap_text=True, vertical="top")
    hoja.freeze_panes = "A2"

    leeme = libro.create_sheet("Léeme")
    for linea in [
        "CASOS FICTICIOS PARA PROBAR LEXBELLADOC",
        "",
        "Todo en este archivo es inventado: personas, empresas, financieras, direcciones y montos.",
        "No representa a ningún cliente, caso ni empresa real. Los números de expediente empiezan con DEMO.",
        "",
        "Para cargarlo en el software (desde la carpeta src, con el entorno virtual activado):",
        "    python -m datos_demo.importar_casos",
        "",
        "Cada fila crea un expediente con su narrativa como nota del caso. Si un expediente ya existe, se omite.",
        "Puedes editar este Excel o agregar filas con las mismas cinco columnas y volver a importar.",
    ]:
        leeme.append([linea])
    leeme["A1"].font = Font(bold=True)
    leeme.column_dimensions["A"].width = 100
    libro.save(ruta)


if __name__ == "__main__":
    filas = construir()
    guardar(filas)
    print(f"{len(filas)} casos ficticios guardados en {SALIDA}")
