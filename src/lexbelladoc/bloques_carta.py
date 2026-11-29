"""Biblioteca de bloques de Lex Bellator para armar el primer borrador (California).

Los textos legales son los de las cartas que la firma ya envió (se tomaron las partes
que no dependen de los hechos de un cliente). Todo lo que depende del caso queda como
[MISSING: ...] para que la redactora lo complete; el bloqueo de aprobación impide aprobar
una carta que todavía los tenga. Las autoridades NO se verificaron en Lexis al armar la
biblioteca: el abogado debe confirmarlas antes de enviar cualquier carta.
"""
from dataclasses import dataclass
from datetime import date, timedelta

from .formato_carta import SEPARADOR_NOTAS

PLAZO_DIAS = 14  # plazo estándar de California en las cartas de la firma


@dataclass(frozen=True)
class Reclamo:
    clave: str
    titulo: str  # encabezado de la subsección en "Claims and Legal Violations"
    asunto: str  # línea para "Issues Presented" (usa {parte})
    ley: tuple  # párrafos de derecho, sin hechos del caso
    aplicacion: str  # lo que la redactora debe completar
    reserva: tuple = ()  # renglones para "Reservation of Rights"
    marcas: tuple = ()  # avisos para el abogado en las notas de la redactora


FALTA = "[MISSING: {}]"

# ---------------------------------------------------------------- Reclamos del instalador

INSTALADOR = (
    Reclamo(
        "enganos", "Deceptive Sales Practices and Misrepresentation",
        "**Misrepresentation in the sale.** Whether {parte}’s sales representative misrepresented the price, savings, or benefits of the system to Client in violation of the Consumers Legal Remedies Act, the Unfair Competition Law, and the False Advertising Law.",
        ("The Consumers Legal Remedies Act, Civil Code § 1750 et seq., prohibits representing that a transaction confers benefits it does not confer, representing that a transaction involves rights, remedies, or obligations it does not involve, and representing that goods or services are of a particular standard, quality, or grade if they are of another. Civ. Code § 1770(a)(5), (7), (14). The Unfair Competition Law, Business and Professions Code § 17200 et seq., independently reaches unlawful, unfair, and fraudulent business practices, and the False Advertising Law, Business and Professions Code § 17500 et seq., prohibits untrue or misleading statements made in connection with the sale of goods or services. A plaintiff has standing under each statute where the plaintiff can show economic injury — that the plaintiff surrendered more, or acquired less, than the plaintiff would have absent the deception. Kwikset Corp. v. Superior Court (2011) 51 Cal.4th 310, 323.",),
        FALTA.format("Apply the facts, in chronological order: who made each representation, when, what the contract actually provides, and the economic injury, with dollar amounts. Name the document and page."),
        ("Civil Code § 1750 et seq. (Consumers Legal Remedies Act), including § 1770(a)(5), (7), and (14)",
         "Business and Professions Code § 17200 et seq. (Unfair Competition Law)",
         "Business and Professions Code § 17500 et seq. (False Advertising Law)"),
    ),
    Reclamo(
        "divulgacion", "Regulatory and Disclosure Violations — Business and Professions Code § 7169",
        "**Solar disclosure document.** Whether the solar energy system disclosure document {parte} provided satisfies Business and Professions Code § 7169.",
        ("Business and Professions Code § 7169(a) directs that the required solar energy system disclosure document provide a consumer, at a minimum, “accurate, clear, and concise information regarding the installation of a solar energy system, total costs of installation, anticipated savings, the assumptions and inputs used to estimate the savings, and the implications of various financing options.” Subdivision (b) requires that this disclosure document “be printed on the front page or cover page of every solar energy contract.”",),
        FALTA.format("Apply the facts: what the disclosure document says about total cost and savings, where it appears in the contract, and how it differs from what Client was told. Name the document and page."),
        ("Business and Professions Code § 7169 (Solar Energy System Disclosure Document)",),
        ("§ 7169 applies only to contracts on or after January 1, 2019. Confirm the contract date before keeping this claim.",),
    ),
    Reclamo(
        "domicilio", "Home Solicitation Sale and the Right to Cancel",
        "**Right to cancel.** Whether the contract complies with the notice requirements of Civil Code § 1689.7, and if not, what effect that has on Client’s right to cancel and on the relief available to Client.",
        ("Because this transaction was solicited and signed away from {parte}’s place of business, the Home Solicitation Sales Act applies. Civil Code § 1689.6(a)(1) gives the buyer the right to cancel a home solicitation contract until midnight of the third business day — or the fifth business day if the buyer is a senior citizen — after the day the buyer signs an agreement that complies with Civil Code § 1689.7. Section 1689.7(g) provides that, until the seller complies with that section’s notice requirements, the buyer may cancel the home solicitation contract.",
         "Independently, Civil Code § 1689.11(c) provides that where a seller’s services have resulted in the alteration of the buyer’s property, “the seller shall restore the property to substantially as good condition as it was at the time the services were rendered.”"),
        FALTA.format("State where the contract was solicited and signed, how much time Client had to review it, whether Client received a written Notice of Cancellation, and whether Client is a senior citizen. If no notice was given, say so and state that Client exercises the right to cancel in this letter."),
        ("Civil Code § 1689.5 et seq., including §§ 1689.6, 1689.7, and 1689.11(c) (Home Solicitation Sales Act)",),
    ),
    Reclamo(
        "permisos", "Permitting and Defective or Incomplete Installation",
        "**Permitting and workmanship.** Whether {parte} obtained, inspected, and closed the permits for the installation, and whether the installation meets the standard of good and workmanlike construction.",
        ("Business and Professions Code § 7110 provides that “[w]illful or deliberate disregard and violation of the building laws of the state, or of any political subdivision thereof,” constitutes a cause for disciplinary action against a licensee. Business and Professions Code § 7109(a) provides that a “willful departure in any material respect from accepted trade standards for good and workmanlike construction” does the same. Obtaining the required permits and seeing that the work is inspected and finaled is the licensed contractor’s own duty, independent of the contract.",),
        FALTA.format("State what the permit record shows (permit number, date opened, inspections recorded, and whether it was ever finaled) and quote the contract language that assigns permits, final inspection, interconnection, and Permission to Operate to {parte}, verbatim and with page citation. A permit that was opened but never finaled is more accurate than “no permit.” Describe each defect or item of property damage with dates and amounts."),
        ("Business and Professions Code §§ 7109 and 7110 (workmanlike construction and compliance with building laws)",),
        ("§§ 7109 and 7110 are licensing-discipline provisions. Confirm with the signing attorney that the letter presents them as the contractor’s standard of conduct and not as a private right of action.",
         "The firm does not pull municipal permits itself. If a permit record was obtained, attach it as an exhibit and frame the claim to what it shows."),
    ),
    Reclamo(
        "garantia", "Federal and State Warranty Act Violations",
        "**Warranty obligations.** Whether {parte} has failed to honor the written warranty, performance guarantee, or implied warranty that applies to the system, in violation of the Magnuson-Moss Warranty Act and applicable California warranty law.",
        ("The Magnuson-Moss Warranty Act gives a consumer who is damaged by the failure of a supplier, warrantor, or service contractor to comply with any obligation under the Act, or under a written warranty, implied warranty, or service contract, the right to “bring suit for damages and other legal and equitable relief,” and allows the court to award the prevailing consumer the costs and expenses of suit, including attorney’s fees. 15 U.S.C. § 2310(d)(1)–(2). Whether a particular guarantee or promise in the contract is a “written warranty” within the meaning of 15 U.S.C. § 2301(6) depends on its terms.",
         "**[VERIFY ON LEXIS — not verified in LexBellaDoc: whether the Song-Beverly Consumer Warranty Act (Civil Code § 1790 et seq.) reaches a solar system installed on a home; confirm the definition of “consumer goods” at § 1791(a), the implied warranty at § 1792, and current case law before citing it in this letter]**"),
        FALTA.format("Quote the warranty or performance-guarantee language from the contract, verbatim and with page citation, and state what failed, when Client reported it, and how {parte} responded. If the guarantee may be a service-level commitment rather than a “written warranty,” say that the firm reserves the point."),
        ("15 U.S.C. § 2310(d) (Magnuson-Moss Warranty Act, civil action and attorney’s fees)",
         "Civil Code § 1790 et seq. (Song-Beverly Consumer Warranty Act), to the extent applicable"),
        ("Confirm on Lexis whether the Song-Beverly Act applies to the installed system before keeping that reference.",),
    ),
    Reclamo(
        "firma", "Defective Electronic Signature and Meaningful Assent",
        "**Electronic signature.** Whether the electronic signature on the agreement is attributable to Client under the federal E-SIGN Act and California’s Uniform Electronic Transactions Act.",
        ("The threshold problem with an electronically signed agreement is attribution. The federal E-SIGN Act, 15 U.S.C. § 7001, and California’s Uniform Electronic Transactions Act, Civil Code § 1633.1 et seq., give an electronic signature the same legal effect as a wet signature, but neither statute relieves the party relying on an electronic signature of establishing that it is attributable to the person against whom it is offered. Attribution may be shown by the context and surrounding circumstances, “including a showing of the efficacy of any security procedure applied to determine the person to which the electronic record or electronic signature was attributable.” Civ. Code § 1633.9. Where a signatory disputes an electronic signature and offers some evidence supporting that dispute, California courts have required the party seeking to enforce the document to carry the burden of proving its authenticity. Ruiz v. Moss Bros. Auto Group, Inc. (2014) 232 Cal.App.4th 836, 844–45; Garcia v. Stoneledge Furniture, LLC (2024) 102 Cal.App.5th 41.",),
        FALTA.format("Apply the facts of the signing: who held the device, whose email address is on the audit trail, how long passed between “Viewed” and “Signed,” and why Client disputes the signature. Do not overstate what the audit trail shows."),
        ("15 U.S.C. § 7001 (federal E-SIGN Act) and Civil Code § 1633.1 et seq. (California Uniform Electronic Transactions Act)",),
    ),
    Reclamo(
        "registros", "Failure to Produce Records",
        "**Production of records.** Whether {parte} must produce, and must preserve, the complete transaction record.",
        ("Client cannot confirm the facts that turn on the transaction file without records that are in {parte}’s exclusive possession. {parte}’s failure to produce that record frustrates Client’s ability to assess its compliance and is a separate basis supporting the claims above. The specific records demanded are set out in the Formal Demand and Preservation of Evidence sections below.",),
        FALTA.format("List the specific records Client cannot obtain without {parte}, for example the complete signed contract, the signing audit trail, and the payment ledger. If a statute required {parte} to provide a document and it was never provided, name the statute and say so."),
    ),
)

# ---------------------------------------------------------------- Reclamos de la financiera

AVISO_HOLDER = ("“NOTICE: ANY HOLDER OF THIS CONSUMER CREDIT CONTRACT IS SUBJECT TO ALL CLAIMS AND DEFENSES WHICH THE DEBTOR COULD ASSERT AGAINST THE SELLER OF GOODS OR SERVICES OBTAINED WITH THE PROCEEDS HEREOF. RECOVERY HEREUNDER BY THE DEBTOR SHALL NOT EXCEED AMOUNTS PAID BY THE DEBTOR HEREUNDER.”")

FINANCIERA = (
    Reclamo(
        "holder", "FTC Holder Rule Liability (16 C.F.R. § 433.2)",
        "**FTC Holder Rule liability.** Whether the Holder Rule notice in the credit contract subjects {parte} to every claim and defense Client could assert against {vendedor}.",
        ("According to Client’s copy of the " + FALTA.format("exact name of the loan agreement") + ", on page " + FALTA.format("X") + " of " + FALTA.format("Y") + ", it states:",
         "> " + AVISO_HOLDER,
         "{parte} is subject to every claim and defense Client could assert against {vendedor}. Because {vendedor}’s conduct supports rescission and restitution, Client is entitled to that same relief against {parte}, subject to the Rule’s cap on recovery to amounts Client has paid under the loan. That cap does not necessarily extend to attorney’s fees, costs, and expenses. The California Legislature enacted Civil Code § 1459.5 to permit a prevailing plaintiff to recover attorney’s fees, costs, and expenses from a defendant named under the Holder Rule “to the fullest extent permissible if the plaintiff had prevailed on that cause of action against the seller.” The California Supreme Court reached the same result on independent grounds in Pulliam v. HNL Automotive, Inc. (2022) 13 Cal.5th 127, holding that the Holder Rule’s recovery cap does not limit attorney’s fees a consumer recovers from a holder under a state prevailing-party fee statute that applies to all defendants, not solely to sellers. To the extent Client prevails on the Consumers Legal Remedies Act claims asserted against {vendedor} and extended to {parte} under the Holder Rule, the Act’s own fee provision, Civil Code § 1780(e), applies on the same basis Pulliam describes. Client preserves the right to argue the point if {parte} contests it."),
        FALTA.format("Confirm the notice above matches Client’s contract word for word and replace it with the exact text if it differs. Then state the seller’s conduct that supports rescission (refer to the claims against the seller) and whether {parte} presently holds the loan."),
        ("FTC Holder Rule (16 C.F.R. § 433.2) and Civil Code § 1459.5 as against {parte} and any subsequent holder of the loan",
         "All claims and defenses preserved against {vendedor} and asserted against {parte} under the Holder Rule, including under the Consumers Legal Remedies Act (Civil Code § 1750 et seq., including § 1780(e)), the Unfair Competition Law (Bus. & Prof. Code § 17200 et seq.), and the False Advertising Law (Bus. & Prof. Code § 17500 et seq.)"),
    ),
    Reclamo(
        "cobranza", "Collection Activity on a Disputed Debt",
        "**Collection on a disputed debt.** Whether continued collection activity on this account, notwithstanding Client’s Holder Rule defenses, violates the Rosenthal Fair Debt Collection Practices Act and the federal Fair Debt Collection Practices Act.",
        ("The Rosenthal Fair Debt Collection Practices Act defines “debt collector” to include “any person who, in the ordinary course of business, regularly, on behalf of himself or herself or others, engages in debt collection,” Civil Code § 1788.2(c), a definition California courts have applied to original creditors collecting their own debts even where those creditors would not qualify as debt collectors under the federal Fair Debt Collection Practices Act. Civil Code § 1788.17 further requires that a debt collector, as so defined, comply with the substantive provisions of the federal Act, 15 U.S.C. § 1692 et seq.",),
        FALTA.format("State what collection activity occurred (dates, who contacted Client, charge-off or referral, credit reporting) and which Rosenthal or federal provision each act violates. Name the exact section."),
        ("Rosenthal Fair Debt Collection Practices Act (Civil Code § 1788 et seq.), including the definitions at § 1788.2(c), the incorporation of federal standards at § 1788.17, and the damages and fee provisions at § 1788.30",
         "Federal Fair Debt Collection Practices Act (15 U.S.C. § 1692 et seq.)"),
    ),
    Reclamo(
        "firma_fin", "Defective Electronic Signature and Electronic Disclosure",
        "**Electronic signature and disclosure.** Whether Client’s consent to electronic execution of the loan and to electronic delivery of its disclosures was validly obtained.",
        ("The federal E-SIGN Act gives an electronic signature the same legal effect as a handwritten one, but it does not, by itself, establish who signed, whether that person intended to sign, or whether the required consent to receive disclosures electronically was validly obtained; attribution turns on the context and circumstances surrounding execution, including the reliability of any identity-verification procedure used. 15 U.S.C. § 7001. California’s Uniform Electronic Transactions Act, Civil Code § 1633.1 et seq., imposes parallel requirements.",),
        FALTA.format("Apply the facts from the signing records (Certificate of Completion, device, email address, identity-verification result, timing). State only what the records show, and say that the full record has been requested."),
        ("Federal E-SIGN Act (15 U.S.C. § 7001 et seq.) and California Uniform Electronic Transactions Act (Civil Code § 1633.1 et seq.)",),
    ),
    Reclamo(
        "espanol", "Spanish-Language Translation Requirement — Civil Code § 1632",
        "**Spanish-language translation.** Whether the loan was negotiated primarily in Spanish without the Spanish translation Civil Code § 1632 requires.",
        ("Civil Code § 1632(b) requires a business that negotiates primarily in Spanish, orally or in writing, to deliver a Spanish translation of certain consumer contracts, including loans and extensions of credit for personal, family, or household purposes, before the consumer executes them. **[VERIFY ON LEXIS — not verified in LexBellaDoc: the firm’s earlier letters cite different subdivisions of § 1632(b) for this rule ((b)(2) and (b)(4)); confirm the correct subdivision and the exact text before sending]**",),
        FALTA.format("Confirm the language in which the loan was negotiated (this depends on what Client tells the firm) and state what translation, if any, Client received. If the record is unclear, plead on information and belief and demand the records that show it."),
        ("Civil Code § 1632 (Spanish-language contract translation)",),
        ("The citation to Civil Code § 1632(b) differs between the firm’s letters; verify the subdivision on Lexis.",),
    ),
    Reclamo(
        "registros_fin", "Failure to Produce Records",
        "**Production of records.** Whether {parte} must produce, and must preserve, the complete loan and servicing record.",
        ("Client cannot confirm the facts that turn on the loan file, including who presently holds the loan and the status of the debt, without records that are in {parte}’s exclusive possession. {parte}’s failure to produce that record frustrates Client’s ability to assess its compliance and is a separate basis supporting the claims above. The specific records demanded are set out in the Formal Demand and Preservation of Evidence sections below.",),
        FALTA.format("List the specific records Client cannot obtain without {parte}, for example the underwriting file, the signing audit trail, the payment ledger, and any assignment documents."),
    ),
)

TIPOS = {
    "instalador": {"nombre": "Against the installer or seller", "reclamos": INSTALADOR,
                   "reservas_fijas": ("15 U.S.C. § 2301 et seq. (Magnuson-Moss Warranty Act), to the extent applicable",
                                      "Common law fraud and negligent misrepresentation, Civil Code §§ 1572, 1709, 1710",
                                      "The implied covenant of good faith and fair dealing, as it bears on {parte}’s performance of and conduct under the contract")},
    "financiera": {"nombre": "Against the lender, holder, or servicer", "reclamos": FINANCIERA,
                   "reservas_fijas": ("15 U.S.C. § 2301 et seq. (Magnuson-Moss Warranty Act, including § 2310(d)), to the extent the Holder Rule extends it",
                                      "Business and Professions Code §§ 7090, 7110, 7153, 7159, and 7169, to the extent the seller’s conduct supports them")},
}

# ---------------------------------------------------------------- Exigencias y conservación

EXIGENCIAS_INSTALADOR = (
    "Cancel the agreement in its entirety;",
    "Remove the system from the property at {parte}’s sole cost, and restore the roof and electrical panel affected by the installation;",
    "Reimburse Client for all amounts paid in connection with this transaction;",
    "Release and terminate any UCC-1 financing statement or other filing made against Client or the property in connection with this system;",
    "Correct any adverse credit reporting associated with this account; and",
    "Confirm in writing that Client has no further payment obligation.",
)

EXIGENCIAS_FINANCIERA = (
    "**Cease collection.** Immediately cease all collection activity on this account, and instruct any third party presently collecting the account to do the same.",
    "**Cancel the loan in full.** Provide written confirmation that the loan is canceled in its entirety and that Client has no further payment obligation.",
    "**Release the security interest.** Release any lien, UCC filing, or security interest recorded in connection with this loan and provide written proof of that release.",
    "**Refund all payments.** Refund all amounts Client has paid under the loan, in an amount to be confirmed upon production of Client’s complete payment history.",
    "**Correct credit reporting.** Instruct all consumer reporting agencies to which this account was reported to delete the tradeline in its entirety, and provide Client written confirmation once completed.",
    "**Address attorney’s fees and costs.** As part of any resolution, address Client’s reasonable attorney’s fees, costs, and expenses; in litigation, Client will seek fees, costs, and expenses to the extent recoverable under Civil Code §§ 1459.5 and 1780(e) notwithstanding the Holder Rule’s cap.",
    "**Execute a mutual written rescission and settlement agreement** memorializing the foregoing.",
    "**Produce the complete transaction file (within {plazo} calendar days of receipt).** Produce the complete record for this transaction, including:",
)

ARCHIVO_FINANCIERA = (
    "The complete loan application and underwriting file, including any documentation of the language in which the application was taken and negotiated",
    "The complete DocuSign envelope, metadata, and any device, browser, or IP logs associated with the loan agreement and every related document",
    "All communications with Client, including any call recordings",
    "The complete servicing history and payment ledger for the loan",
    "Any assignment, sale, or transfer documentation affecting the loan, and identification of its current holder",
    "The program, dealer, and servicing agreements establishing the respective roles of each party",
)

CONSERVAR = (
    "The complete file for this transaction, including the contract, application, and any underwriting or credit record",
    "The complete DocuSign envelope, Certificate of Completion, metadata, and any device, browser, or IP logs",
    "All account notes, CRM entries, and internal communications concerning Client’s account",
    "All communications with Client by any means, including call recordings, text messages, and emails",
    "All billing, payment, and collection records, including credit-reporting entries, for this account",
)
CONSERVAR_INSTALADOR = (
    "All records concerning the design, sizing, and production estimates for the system, and the sales representations made to Client",
    "All permit, inspection, and interconnection records for the system",
)
CONSERVAR_FINANCIERA = (
    "Any assignment, sale, or transfer documentation affecting the loan",
    "The program, dealer, and servicing agreements between the lender, the servicer, and the seller",
)


class OpcionesInvalidas(Exception):
    pass


def fecha_larga(d: date) -> str:
    return f"{d:%B} {d.day}, {d.year}"


def reclamos_de(tipo: str):
    if tipo not in TIPOS:
        raise OpcionesInvalidas("Choose who the letter is addressed to.")
    return TIPOS[tipo]["reclamos"]


def _f(texto: str, campos: dict) -> str:
    return texto.format(**campos)


def _o_falta(valor: str, descripcion: str) -> str:
    valor = (valor or "").strip()
    return valor if valor else FALTA.format(descripcion)


def armar_carta(expediente, opciones: dict) -> str:
    """Devuelve el texto completo del primer borrador, con el marcado de formato_carta."""
    tipo = opciones.get("tipo", "")
    disponibles = {r.clave: r for r in reclamos_de(tipo)}
    claves = [c for c in opciones.get("reclamos", []) if c in disponibles]
    if not claves:
        raise OpcionesInvalidas("Choose at least one claim.")
    if any(c not in disponibles for c in opciones.get("reclamos", [])):
        raise OpcionesInvalidas("One of the selected claims doesn't apply to this type of letter.")
    notas = [n.texto.strip() for n in expediente.notas if n.texto.strip()]
    if not notas:
        raise OpcionesInvalidas("Add at least one note with the facts of the case first.")

    envio = opciones.get("fecha_envio") or date.today()
    limite = envio + timedelta(days=PLAZO_DIAS)
    parte = expediente.compania
    campos = {
        "parte": parte, "plazo": PLAZO_DIAS,
        "vendedor": _o_falta(opciones.get("vendedor"), "seller or installer name") if tipo == "financiera" else parte,
    }
    reclamos = [disponibles[c] for c in claves]
    esta = lambda texto: _f(texto, campos)  # noqa: E731
    producto = _o_falta(opciones.get("contrato"), "type of contract, for example solar loan, lease, or purchase agreement")

    L = []  # bloques separados por línea en blanco
    L += ["^ **PRE-LITIGATION SETTLEMENT COMMUNICATION**",
          "**This letter is submitted in connection with a disputed matter for purposes of settlement. To the extent this letter addresses claims arising under California law, it is offered subject to California Evidence Code § 1152. To the extent this letter addresses claims arising under federal law, it is additionally offered subject to Federal Rule of Evidence 408. No statement in this letter is intended as, and none should be construed as, an admission of liability or fact by either party.**",
          "**VIA CERTIFIED MAIL AND EMAIL**",
          f"{parte}\nAttn: Legal Department\n{expediente.direccion_compania.strip()}\nEmail: {_o_falta(opciones.get('correo'), 'recipient email address')}",
          fecha_larga(envio),
          f"**Re:** Pre-Litigation Demand for Rescission — {expediente.nombre_cliente}\n"
          f"**Client:** {expediente.nombre_cliente}\n"
          f"**Property:** {_o_falta(opciones.get('propiedad'), 'property address')}\n"
          f"**Contract Date:** {_o_falta(opciones.get('fecha_contrato'), 'contract date')}\n"
          f"**Contract Price:** {_o_falta(opciones.get('precio'), 'contract price or monthly payment')}\n"
          f"**System Size:** {_o_falta(opciones.get('tamano'), 'system size')}\n"
          f"**Response Requested: On or before {fecha_larga(limite)} — {PLAZO_DIAS} calendar days from the date of this letter**",
          "To Whom It May Concern:"]
    resumen = expediente.descripcion.strip()
    L.append(f"This firm represents {expediente.nombre_cliente} (“Client”) in connection with the {producto} identified above. "
             + (resumen + " " if resumen else "")
             + "This letter sets out the claims presently available on the record, identifies what remains unresolved, and states what Client requires to resolve this matter. "
             + esta("This letter is not exhaustive. Client reserves the right to amend and supplement all claims and demands upon receipt of the complete transaction record, much of which remains in {parte}’s exclusive possession."))

    L.append("## I. ISSUES PRESENTED")
    L.append("\n".join(f"{i}. {esta(r.asunto)}" for i, r in enumerate(reclamos, 1)))

    L.append("## II. BACKGROUND FACTS")
    L.append("The following facts are based on Client’s account and the documents produced to date. Where " + parte + " possesses the complete record, it is obligated to preserve and produce it.")
    for nota in notas:
        L += [p.strip() for p in nota.split("\n\n") if p.strip()]
    L.append(FALTA.format("Confirm each fact against the client’s documents. Add dates, dollar amounts, and document page citations that are not in the notes."))

    L.append("## III. CLAIMS AND LEGAL VIOLATIONS")
    for letra, r in zip("ABCDEFGH", reclamos):
        L.append(f"### {letra}. {r.titulo}")
        for p in r.ley:
            L.append(esta(p) if not p.startswith("> ") else "> " + esta(p[2:]))
        L.append(esta(r.aplicacion))

    L.append("## IV. FORMAL DEMAND — RESCISSION")
    L.append(f"Client demands rescission. This is a single, integrated demand, itemized below for clarity. {parte} must:")
    if tipo == "instalador":
        L.append("\n".join("- " + esta(x) for x in EXIGENCIAS_INSTALADOR))
        L.append(FALTA.format("add any other relief specific to this case, or delete this line"))
    else:
        extra = ", and under Civil Code § 1788.30(c) to the extent the Rosenthal Act claim is established" if "cobranza" in claves else ""
        items = [esta(x) for x in EXIGENCIAS_FINANCIERA]
        items[5] = items[5].rstrip(".") + extra + "."
        L.append("\n".join(f"{i}. {x}" for i, x in enumerate(items, 1)))
        L.append("\n".join("- " + x for x in ARCHIVO_FINANCIERA))
    L.append(FALTA.format("state the amounts Client has paid to date and any restoration of consideration issue; say that Client is willing to discuss a coordinated resolution once the production is complete, if that is the strategy"))

    L.append("## V. PRESERVATION OF EVIDENCE (LITIGATION HOLD)")
    L.append(esta("This letter constitutes a formal litigation hold. {parte}, and each of its affiliates, agents, vendors, and servicers, are on notice that litigation or arbitration is reasonably anticipated and must preserve, and not alter, delete, or destroy, all documents and electronically stored information relating to this dispute, including but not limited to:"))
    especificos = CONSERVAR_INSTALADOR if tipo == "instalador" else CONSERVAR_FINANCIERA
    L.append("\n".join("- " + x for x in CONSERVAR + especificos))
    L.append(esta("{parte} must immediately suspend any automatic deletion, overwrite, or recycling protocol that could destroy any of the foregoing. This is a request that {parte} preserve evidence in light of reasonably anticipated litigation; it does not assert that {parte} is presently under a court-ordered discovery obligation. Deletion, overwriting, or alteration after receipt of this notice may constitute spoliation and will be addressed accordingly should litigation follow."))

    L.append("## VI. DEADLINE AND CONSEQUENCES OF NON-COMPLIANCE")
    L.append(f"{parte} must respond in writing on or before {fecha_larga(limite)} — {PLAZO_DIAS} calendar days from the date of this letter. If {parte} does not agree to rescission and complete the production requested above within that period, Client will consider all options available to Client, including filing a civil action asserting the claims described in this letter and seeking damages, restitution, statutory remedies, and attorney’s fees where available.")

    L.append("## VII. RESERVATION OF RIGHTS")
    L.append("This letter is not exhaustive. Client reserves all rights and remedies available to Client, whether or not specifically referenced above, including without limitation claims and rights arising under:")
    reservas = [esta(x) for r in reclamos for x in r.reserva] + [esta(x) for x in TIPOS[tipo]["reservas_fijas"]]
    reservas.append("Any claim arising from further information produced in response to this letter")
    L.append("\n".join("- " + x + (";" if i < len(reservas) else ".") for i, x in enumerate(reservas, 1)))
    L.append("Client expressly reserves the right to amend and supplement each of the foregoing upon receipt of the complete transaction record demanded in this letter.")

    L.append("## VIII. CONCLUSION")
    L.append(FALTA.format("3 or 4 sentences in the client’s plain voice: what Client came for, what Client got, and what Client wants"))
    L.append("Client prefers to resolve this without litigation. Please direct all communications to counsel.")
    L.append("Sincerely,")
    L.append("**Pankaj S. Raval, Founder**\n**Lex Bellator, APLC**\n13925 City Center Dr, Ste 267\nChino Hills, CA 91709\nadmin@lexbellatorlaw.com")

    carta = "\n\n".join(L).replace("..", ".")  # nombres que terminan en "Inc." al final de una oración
    marcas = [m for r in reclamos for m in r.marcas]
    return carta + "\n\n" + _notas(carta, tipo, reclamos, marcas)


def _notas(carta: str, tipo: str, reclamos, marcas) -> str:
    import re
    faltan = len(re.findall(r"\[MISSING", carta))
    verificar = len(re.findall(r"\[VERIFY ON LEXIS", carta))
    lineas = [
        SEPARADOR_NOTAS,
        f"Assembled from the Lex Bellator letter library. Type: {TIPOS[tipo]['nombre']}. Claims: " + ", ".join(r.titulo for r in reclamos) + ".",
        f"Resolve before approval: {faltan} [MISSING] and {verificar} [VERIFY ON LEXIS] marker(s). The system will not let the Supervisor approve the letter while any remain.",
        "The legal text comes from letters the firm already sent. It was not re-verified when this draft was assembled: confirm every statute and case is current on Lexis before sending.",
    ]
    lineas += marcas
    lineas += [
        "Not included: the firm’s sections on contractual duties versus performance, responsibility for sales and workmanship, and systemic conduct. Add them by hand if the case calls for them.",
        "Earlier letters state that the letter does not invoke the Civil Code § 1782 pre-suit notice period; this draft omits that sentence. Ask the signing attorney whether to include it.",
        "This library covers California only. Arizona and Texas letters need different statutes and deadlines.",
    ]
    return "\n".join(lineas)
