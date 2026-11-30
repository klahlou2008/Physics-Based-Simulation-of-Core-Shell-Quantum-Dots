"""Generate the scientific report from the saved numerical results."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from matplotlib import get_data_path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
OUTPUT = ROOT / "docs" / "Scientific_Report.pdf"
PROJECT_TITLE = "Physics-Based Simulation of Core–Shell Quantum Dots"
INK = colors.HexColor("#152a37")
TEAL = colors.HexColor("#086451")
MUTED = colors.HexColor("#455e6b")
font_dir = Path(get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("ReportSans", str(font_dir / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("ReportSans-Bold", str(font_dir / "DejaVuSans-Bold.ttf")))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="ReportTitle", fontName="ReportSans-Bold", fontSize=16, leading=32,
                          textColor=INK, spaceAfter=11))
styles.add(ParagraphStyle(name="Subtitle", fontName="ReportSans", fontSize=12, leading=16,
                          textColor=MUTED, spaceAfter=20))
styles.add(ParagraphStyle(name="Section", fontName="ReportSans-Bold", fontSize=17, leading=21,
                          spaceBefore=12, spaceAfter=7, textColor=TEAL))
styles.add(ParagraphStyle(name="Body", fontName="ReportSans", fontSize=10.3, leading=14.3,
                          textColor=INK, spaceAfter=8))
styles.add(ParagraphStyle(name="Caption", fontName="ReportSans", fontSize=9, leading=12,
                          textColor=MUTED, spaceAfter=8))
styles.add(ParagraphStyle(name="Equation", fontName="ReportSans", fontSize=10.6, leading=15,
                          textColor=TEAL, alignment=TA_CENTER, spaceBefore=2, spaceAfter=9))


def panel(rows, widths):
    t = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dcefe8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f1f6f6"), colors.white]),
        ("TEXTCOLOR", (0, 0), (-1, -1), INK), ("FONTNAME", (0, 0), (-1, 0), "ReportSans-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5), ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("ReportSans-Bold", 8)
    canvas.setFillColor(TEAL)
    canvas.drawString(47, A4[1] - 33, PROJECT_TITLE.upper())
    canvas.drawRightString(A4[0] - 47, A4[1] - 33, "TKS  /  ITERATE")
    canvas.setStrokeColor(colors.HexColor("#a7cac0"))
    canvas.line(47, A4[1] - 40, A4[0] - 47, A4[1] - 40)
    canvas.setFillColor(MUTED)
    canvas.setFont("ReportSans", 8)
    canvas.drawString(47, 30, "Quantum dot optical spectra  |  November 2026")
    canvas.drawRightString(A4[0] - 47, 30, str(doc.page))
    canvas.restoreState()


def main():
    report = json.loads((RESULTS / "validation.json").read_text())
    performance = json.loads((RESULTS / "benchmark.json").read_text())
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=A4, leftMargin=47, rightMargin=47,
                            topMargin=57, bottomMargin=44, title=PROJECT_TITLE,
                            author="TKS Iterate Project")
    s = []
    def para(value, style="Body"):
        s.append(Paragraph(escape(value), styles[style]))

    para(PROJECT_TITLE, "ReportTitle")
    para("A finite-barrier simulator for core/shell quantum dot spectroscopy", "Subtitle")
    para("Abstract", "Section")
    para("We built a radial effective-mass solver that predicts the confined electronic gap, first-exciton absorption and band-edge photoluminescence from composition and geometry. We compared two CdSe/CdS band alignments against five independently sized ensembles from one publication. A radius-dependent conduction offset reduced peak error in that series and increased it in a separate thicker-shell sample. The tested simulator generated 1,000 synthetic configurations with full sampled spectra.")
    para("Question and method selection", "Section")
    para("Does an independently inferred change in the CdSe/CdS electron confinement potential improve optical predictions? Finite-barrier effective mass permits a quantitative benchmark, fast batch runs and direct inspection of radial wavefunctions. Multiband k·p would resolve valence mixing, tight binding would describe strain and atomistic geometry, and DFT-based approaches would address microscopic interactions and line shapes. The present experimental coverage cannot constrain those extensions.")
    para("Physical and numerical model", "Section")
    para("We solve the position-dependent BenDaniel–Duke effective-mass operator independently for electrons and holes. Core and shell regions are spherical, isotropic and concentric. Piecewise band offsets and masses change at the interface. The outer sphere includes 2 nm of high-barrier material with unit effective mass. At the origin the radial flux vanishes, and the outer radius has a Dirichlet boundary.")
    para("H = −∇·[(ℏ² / 2m*)∇] + V       Eopt = Eg,bulk + Ee + Eh − J", "Equation")
    para("The finite-volume flux weights each interface by r² and the series resistance of the neighboring half cells. Shell edges coincide with grid faces. Transforming with the square root of spherical cell volume gives a real symmetric tridiagonal problem. The standard maximum radial spacing is 0.02 nm. The first-order monopole Coulomb term uses J = (e²/4πε₀εr) × ⟨1/max(re,rh)⟩ with static core screening. Wavefunctions remain independent.")
    para("Absorption sums Gaussian-broadened equal-angular-momentum transitions up to l = 2 and three radial states per carrier. Relative strength scales with squared electron–hole envelope overlap and magnetic degeneracy. PL uses the relaxed lowest exciton with a fixed 63 meV Stokes shift from an independent development sample. Assumed linewidths are 75 meV for absorption and 100 meV for PL. The export contains relative intensity on a 1 nm grid from 330 to 1000 nm.")
    para("Numerical replication of a published point", "Section")
    benchmark = report["benchmark"]
    para(f"García-Santamaría et al. Fig. S2a gives approximately {benchmark['read_ev']:.2f} ± {benchmark['read_uncertainty_ev']:.2f} eV for the 1S transition at 1.5 nm core radius and 2 nm CdS shell. The fixed-offset reconstruction gives {benchmark['simulation_ev']:.3f} eV. This checks one published result within graphical precision. The original model includes a more detailed treatment of interface polarization.")
    s.append(PageBreak())
    para("Experimental evaluation", "ReportTitle")
    para("The primary holdout uses the five CdSe/CdS samples S1–S5 from Purcell-Milton et al. Table 1. Core and total diameters were measured by TEM. Model selection and line widths used no optical peaks from that table. The Stokes shift comes from Jia et al. (585 nm absorption and 603 nm PL). The only ablation changes the conduction offset from 0.32 eV to an interpolation of Hoffman et al.’s 0.18/0.04/0 eV at 1.3/2.0/2.6 nm. Hole barrier, optical broadening and Stokes shift are identical.")
    rows = [["Model", "Abs. MAPE", "PL MAPE", "Abs. MAE", "PL MAE"]]
    for name, values in report["holdout"].items():
        a, p = values["absorption"], values["emission"]
        rows.append([name, f"{a['mape_pct']:.2f}%", f"{p['mape_pct']:.2f}%",
                     f"{a['mae_nm']:.2f} nm", f"{p['mae_nm']:.2f} nm"])
    s.append(panel(rows, [131, 90, 90, 87, 87]))
    s.append(Spacer(1, 9))
    para("MAPE is the mean of |predicted − measured| / measured, expressed as a percentage. Both models pass the 10% target separately for absorption and PL on this shell series. The fixed baseline underpredicts measured wavelengths. The radius-dependent variant predicts a closer shell-thickness trend. The five ensembles share a seed batch, which limits independent evidence about core-size generalization.")
    s.append(Image(str(RESULTS / "comparison.png"), width=489, height=299))
    para("Top: identical held-out shell series for the two models. Bottom: full-curve comparison for Chen et al. Fig. 1c in absolute wavelength coordinates. Measured absorption includes a rising high-energy background beyond the model’s discrete transitions. Each trace is normalized per channel.", "Caption")
    transfer = report["transfer"]
    para(f"The independent transfer sample has a 2.2 nm core radius and 2.4 nm CdS shell. The digitized first absorption and PL peaks are about {report['transfer_measured']['absorption_nm']:.0f} and {report['transfer_measured']['emission_nm']:.0f} nm (±9 nm graphical reading). Fixed-offset errors are about {transfer['fixed-offset']['absorption_error_pct']:.1f}% and {transfer['fixed-offset']['emission_error_pct']:.1f}%. Radius-offset errors rise to {transfer['radius-offset']['absorption_error_pct']:.1f}% and {transfer['radius-offset']['emission_error_pct']:.1f}%. The latter PL result is within graphical uncertainty of the 10% threshold.")
    s.append(PageBreak())
    para("Discussion and reproducibility", "ReportTitle")
    para("Geometry dominates numerical error", "Section")
    numerical = report["convergence"]
    fine = numerical[-1]["absorption_nm"]
    standard = next(r["absorption_nm"] for r in numerical if r["step_nm"] == .02)
    effect = report["maximum_radius_sensitivity_nm"]
    para(f"For the radius-offset model at 1.4 nm core radius and 0.85 nm shell, reducing the maximum cell width from 0.02 to 0.005 nm changes the first absorption peak by {abs(standard-fine):.2f} nm.")
    para(f"A common ±0.2 nm shift of core radius at each measured fixed outer diameter changes model peaks by up to {effect['absorption']:.1f} nm for absorption and {effect['emission']:.1f} nm for PL. This is a sensitivity challenge based on observed TEM dispersion. It is distinct from a statistical confidence interval on the mean geometry. One should interpret wavelength agreement to subnanometer precision in that context.")
    para("Predictive domain", "Section")
    para("The radius-dependent variant offers evidence of improvement within the 1.4 nm core series. The fixed-offset model remains the default because the transfer sample favors it. The simulator uses one-band parabolic masses, spherical geometry and averaged screening. It omits valence mixing, explicit strain, dielectric self-energy, a phonon model and continuum absorption. Linewidths and ensemble size distributions are not fitted. The PL curve is a phenomenological single line. No individual-dot spectral accuracy or quantum-yield prediction was established. CdSe/ZnS and ZnSe/ZnS results are exploratory.")
    para("Throughput and downstream use", "Section")
    para(f"The CPU run generated {performance['count']:,} CdSe/CdS geometries in {performance['seconds_solve']:.2f} s and wrote the archive in {performance['seconds_archive']:.2f} s. Both arrays round-tripped exactly. Each synthetic row carries a model version, geometry, solver configuration and shared wavelength grid. For Create, group neighboring geometries across training and validation splits and retain independent lab datasets for evaluation.")
    para("References", "Section")
    for value in [
        "García-Santamaría et al. Nano Letters (2009). doi:10.1021/nl901681d. SI Table S1 and Fig. S2a.",
        "Hoffman et al. RSC Advances (2021). doi:10.1039/D1RA07556J.",
        "Jia et al. Chemical Science (2016). doi:10.1039/C6SC00192K.",
        "Purcell-Milton et al. ACS Nano (2017). doi:10.1021/acsnano.7b04199.",
        "Chen et al. Nature Materials (2013). doi:10.1038/nmat3539. Figs. 1c and 2.",
        "Mantashian et al. Nanomaterials (2021). doi:10.3390/nano11051274.",
    ]:
        para(value, "Caption")
    para("The project bundle contains machine-readable measurements, data provenance, implementation, tests and the editable report generator.", "Caption")
    doc.build(s, onFirstPage=page_number, onLaterPages=page_number)


if __name__ == "__main__":
    main()
