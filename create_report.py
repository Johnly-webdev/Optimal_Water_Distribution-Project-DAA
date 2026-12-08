from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Preformatted, KeepTogether
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.colors import HexColor
from aquaflow.algorithms import solve_distribution, compare_pipeline_failure
from aquaflow.sample_data import DEMO_NETWORK

OUT='/mnt/data/AquaFlow_Project_Report.pdf'
navy=HexColor('#102d39'); teal=HexColor('#087e8b'); pale=HexColor('#e8f5f4'); grey=HexColor('#607780')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='CoverKicker', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=10, leading=14, textColor=grey, tracking=1.2))
styles.add(ParagraphStyle(name='CoverTitle', parent=styles['Title'], fontName='Helvetica-Bold', fontSize=26, leading=32, textColor=navy, alignment=TA_CENTER, spaceAfter=14))
styles.add(ParagraphStyle(name='CoverSub', parent=styles['Normal'], fontName='Helvetica', fontSize=12, leading=18, textColor=grey, alignment=TA_CENTER))
styles.add(ParagraphStyle(name='H1x', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=16, leading=20, textColor=navy, spaceBefore=10, spaceAfter=8))
styles.add(ParagraphStyle(name='H2x', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=11, leading=14, textColor=teal, spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle(name='Bodyx', parent=styles['BodyText'], fontName='Helvetica', fontSize=9, leading=13, textColor=HexColor('#263f48'), spaceAfter=6))
styles.add(ParagraphStyle(name='Smallx', parent=styles['BodyText'], fontName='Helvetica', fontSize=8, leading=11, textColor=grey))
styles.add(ParagraphStyle(name='CodeX', parent=styles['Code'], fontName='Courier', fontSize=7.2, leading=9, backColor=HexColor('#f3f7f7'), borderColor=HexColor('#dce8e8'), borderWidth=.5, borderPadding=7, spaceBefore=4, spaceAfter=8))

def P(txt, style='Bodyx'): return Paragraph(txt, styles[style])
def footer(canvas, doc):
    canvas.saveState(); w,h=A4
    canvas.setStrokeColor(HexColor('#dce8e8')); canvas.line(18*mm,15*mm,w-18*mm,15*mm)
    canvas.setFont('Helvetica',7); canvas.setFillColor(grey)
    canvas.drawString(18*mm,10*mm,'AquaFlow — DAA Mini Project')
    canvas.drawRightString(w-18*mm,10*mm,f'Page {doc.page}')
    canvas.restoreState()

doc=SimpleDocTemplate(OUT,pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=22*mm)
story=[]
# Cover
story += [Spacer(1,18*mm),P('DESIGN AND ANALYSIS OF ALGORITHMS (DAA) — MINI PROJECT','CoverKicker'),Spacer(1,30*mm),P('OPTIMAL WATER DISTRIBUTION<br/>NETWORK AND FLOW MANAGEMENT SYSTEM','CoverTitle'),P('AquaFlow: A Capacity-Constrained Water Distribution Optimization System Using Graph Theory and Maximum Flow Algorithms','CoverSub'),Spacer(1,22*mm)]
story += [P('<b>SUBMITTED BY</b>','H2x')]
cover=Table([[P('<b>S. No.</b>'),P('<b>Student Name</b>'),P('<b>Enrollment Number</b>')],['1','[Student Name]','[Enrollment Number]'],['2','[Student Name]','[Enrollment Number]'],['3','[Student Name]','[Enrollment Number]']],colWidths=[25*mm,75*mm,65*mm],rowHeights=[10*mm]*4)
cover.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#edf3f6')),('GRID',(0,0),(-1,-1),.5,HexColor('#aabac1')),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),8),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),7)]))
story += [cover,Spacer(1,40*mm),P('<b>Technology Stack:</b> Python 3, FastAPI, Graph Algorithms, HTML, CSS, JavaScript','Bodyx'),P('<b>Repository:</b> [Add GitHub repository URL after publishing]','Bodyx'),PageBreak()]

story += [P('Project Report: Optimal Water Distribution Network and Flow Management System','H1x'),P('1. Project Description &amp; Objective','H1x'),P('AquaFlow is a water distribution optimization system designed using core principles of Design and Analysis of Algorithms. Municipal water networks consist of reservoirs, treatment plants, pumping stations, junctions and consumer zones connected through pipelines with limited carrying capacities. A poor allocation can leave some destinations underserved while pipeline capacity remains constrained.','Bodyx'),P('The system models the infrastructure as a directed, capacitated graph. Vertices represent infrastructure locations and directed edges represent pipelines. The capacity of each edge specifies the maximum flow it can carry. The system computes the maximum total water that can be delivered from a source reservoir to multiple destination zones, while ensuring that no pipeline exceeds its capacity and no destination receives more than its stated demand.','Bodyx'),P('<b>Primary objective:</b> Maximize total delivered water subject to pipeline-capacity and destination-demand constraints.','Bodyx'),P('2. System Workflow','H1x')]
workflow=[('1. Network Input &amp; Validation','The administrator supplies the source reservoir, node information, destination demands, pipeline directions and capacities. The system validates node references, unique IDs and non-negative capacities.'),('2. Graph Construction','The network is converted into a directed graph. Each pipeline becomes a directed edge with its capacity. A residual reverse edge is maintained for algorithmic flow adjustment.'),('3. Multiple-Destination Transformation','A synthetic super-sink is added. Every destination is connected to it by an edge whose capacity equals that destination’s demand. This caps delivery to each zone.'),('4. Maximum-Flow Optimization','Dinic’s algorithm constructs level graphs using BFS and sends blocking flows using DFS. Residual capacities are updated until no augmenting path remains.'),('5. Allocation &amp; Capacity Audit','The system reports delivered flow, unmet demand, destination satisfaction and per-pipeline utilization.'),('6. Failure Simulation','An administrator can remove a selected pipeline temporarily. The system solves the modified network and compares its throughput with the baseline.')]
for a,b in workflow: story.append(P(f'<b>{a}:</b> {b}'))
story += [P('3. Algorithmic &amp; System Architecture','H1x')]
rows=[[P('<b>Component / Module</b>'),P('<b>Algorithmic Role &amp; Implementation</b>')]]
for a,b in [('Directed Graph Model','Stores nodes and directed capacity-constrained pipeline edges.'),('Residual Network','Tracks remaining forward capacity and reversible flow on reverse edges.'),('Dinic Maximum-Flow Solver','Uses BFS level graphs and DFS blocking-flow computation to find maximum source-to-sink flow.'),('Super-Sink Demand Adapter','Connects all destination nodes to a synthetic sink with edge capacity equal to requested demand.'),('Allocation &amp; Audit Engine','Derives destination delivery, shortfall and pipeline utilization from final residual capacities.'),('Failure / Resilience Engine','Recomputes maximum flow after temporarily removing a pipeline and measures throughput loss.'),('Backend &amp; Dashboard','FastAPI exposes optimization endpoints; browser dashboard displays results and outage simulations.')]: rows.append([P(f'<b>{a}</b>','Smallx'),P(b,'Smallx')])
t=Table(rows,colWidths=[48*mm,117*mm],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#edf3f6')),('GRID',(0,0),(-1,-1),.4,HexColor('#b9c8cd')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)])); story.append(t)
story += [P('3.1 Maximum-Flow Formulation','H2x'),P('Let G = (V, E) be a directed graph. Each edge (u, v) has capacity c(u, v), and each destination d has demand q(d). The objective is to maximize total flow from source s to the synthetic sink t, subject to: (i) 0 ≤ f(u, v) ≤ c(u, v) for every pipeline; (ii) flow conservation at every intermediate node; and (iii) total delivery to destination d ≤ q(d).','Bodyx'),P('The super-sink transformation converts the multiple-destination problem into a conventional single-source, single-sink maximum-flow problem.','Bodyx'),P('3.2 Complexity Analysis','H2x'),P('For a general directed network, Dinic’s algorithm has an O(V²E) time bound. The super-sink transformation adds one vertex and one edge per destination, so the transformed graph has V + 1 vertices and E + D edges, where D is the number of destinations. Space complexity is O(V + E) for the adjacency-list residual graph.','Bodyx'),PageBreak()]

story += [P('4. Setup, Execution &amp; Verification','H1x'),P('The application is implemented in Python with a FastAPI backend and a browser-based dashboard. The sample dataset is bundled with the project.','Bodyx'),P('4.1 Environment Setup &amp; Server Launch (Windows PowerShell)','H2x'),Preformatted('py -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1\npython -m pip install -r requirements.txt\nuvicorn aquaflow.main:app --reload',styles['CodeX']),P('Open http://127.0.0.1:8000 in a browser. Interactive API documentation is available at http://127.0.0.1:8000/docs.','Bodyx'),P('4.2 Core Algorithm (Simplified Pseudocode)','H2x'),Preformatted('MAX-FLOW(G, source, sink):\n    total_flow = 0\n    while BFS can reach sink in residual graph:\n        construct level graph\n        while DFS can send positive blocking flow:\n            update forward residual capacity\n            update reverse residual capacity\n            add sent amount to total_flow\n    return total_flow',styles['CodeX']),P('4.3 Automated Test Suite','H2x'),Preformatted('python -m unittest discover -s tests -v',styles['CodeX']),P('The included test suite checks the expected demonstration flow, pipeline-capacity invariants, destination-demand limits, pipeline failure behavior, unknown pipeline handling and rejection of negative capacities.','Bodyx')]

result=solve_distribution(DEMO_NETWORK)
story += [P('5. Sample Demonstration Output','H1x'),P('The default demonstration network represents a hypothetical city water grid with one reservoir, one treatment plant, two junctions and three destination zones. The network uses ML/day as its flow unit.','Bodyx')]
# dataset summary table
summary=[[P('<b>Destination</b>'),P('<b>Demand (ML/day)</b>')]]
for n in DEMO_NETWORK['nodes']:
    if n.get('type')=='destination': summary.append([n['name'],str(n['demand'])])
t=Table(summary,colWidths=[100*mm,65*mm]); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#edf3f6')),('GRID',(0,0),(-1,-1),.4,HexColor('#b9c8cd')),('FONTSIZE',(0,0),(-1,-1),8),('PADDING',(0,0),(-1,-1),6)])); story.append(t)
story += [Spacer(1,5*mm),P(f'<b>Solver result:</b> {result["total_flow"]} ML/day maximum flow against {result["total_demand"]} ML/day total demand. Unmet demand is {result["unmet_demand"]} ML/day; overall demand satisfaction is {result["network_efficiency_percent"]}%.','Bodyx'),P('5.1 Destination Allocation Summary','H2x')]
rows=[[P('<b>Destination</b>'),P('<b>Demand</b>'),P('<b>Delivered</b>'),P('<b>Shortfall</b>'),P('<b>Satisfaction</b>')]]
for d in result['destinations']: rows.append([d['name'],str(d['demand']),str(d['delivered']),str(d['shortfall']),f'{d["satisfaction_percent"]}%'])
t=Table(rows,colWidths=[62*mm,24*mm,24*mm,24*mm,31*mm],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#edf3f6')),('GRID',(0,0),(-1,-1),.4,HexColor('#b9c8cd')),('FONTSIZE',(0,0),(-1,-1),7),('PADDING',(0,0),(-1,-1),5)])); story.append(t)
story += [P('5.2 Pipeline Capacity Audit','H2x')]
rows=[[P('<b>Pipeline</b>'),P('<b>Route</b>'),P('<b>Flow / Capacity</b>'),P('<b>Utilization</b>')]]
for p in result['pipelines']: rows.append([p['pipeline_id'],f'{p["from"]} → {p["to"]}',f'{p["flow"]} / {p["capacity"]}',f'{p["utilization_percent"]}%'])
t=Table(rows,colWidths=[24*mm,66*mm,39*mm,36*mm],repeatRows=1); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#edf3f6')),('GRID',(0,0),(-1,-1),.4,HexColor('#b9c8cd')),('FONTSIZE',(0,0),(-1,-1),7),('PADDING',(0,0),(-1,-1),5)])); story.append(t)
story += [P('5.3 Verification Summary','H2x'),P('All six included unit tests pass. The checks confirm that the computed allocation never exceeds a pipeline capacity or a destination demand. The outage test also confirms that removing a pipeline cannot increase the maximum deliverable flow.','Bodyx'),P('6. Assumptions, Limitations &amp; Future Scope','H1x'),P('<b>Assumptions:</b> The network is directed; capacities and demands use a common unit; the model represents one steady-state planning period; all input capacities are treated as available.','Bodyx'),P('<b>Limitations:</b> The current model does not calculate hydraulic pressure, pipe friction, elevation head, pump energy, water quality, leakage, storage dynamics or time-varying demand. It should be interpreted as a graph-theoretic flow optimization demonstrator, not an engineering-grade hydraulic design tool.','Bodyx'),P('<b>Future enhancements:</b> Add priority-weighted destination allocation, multiple supply sources, storage reservoirs, cost-aware min-cost flow, time-dependent demand, leakage estimation and integration with hydraulic simulation software.','Bodyx'),P('7. Conclusion','H1x'),P('AquaFlow demonstrates how graph theory and maximum-flow optimization can support water distribution planning. By modelling pipelines as capacity-constrained directed edges and destination demands through a super-sink transformation, the system calculates the maximum total deliverable water and provides transparent allocation and capacity reports. Its outage simulation further demonstrates how algorithmic analysis can help assess network resilience.','Bodyx'),P('Appendix: Project Structure','H1x'),Preformatted('AquaFlow/\n  aquaflow/\n    algorithms.py       # Dinic solver and flow analysis\n    main.py             # FastAPI routes\n    sample_data.py      # Demonstration network\n  static/               # Dashboard HTML, CSS and JS\n  tests/                # Unit tests\n  requirements.txt\n  README.md',styles['CodeX'])]

doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
