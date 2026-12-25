from pathlib import Path
src=Path(__file__).with_name('generate_v120_finale.py')
s=src.read_text()
namespace={'__file__':str(src)}
exec(s[:s.index('B.emit=rainhall;')],namespace)
part=s[s.index('def room('):s.index('for v in [\'closed\',\'open\',\'revealed\']')]
part=part.replace("if truth:emit(B.P,'c1_truth_solved' if variant=='solved' else 'c1_truth',160,112,1.25)","if truth:emit(B.P,'c1_hiddenroom_collected' if variant=='collected' else ('c1_hiddenroom_solved' if variant=='solved' else 'c1_hiddenroom_evidence'))")
start=part.index("        B.path('M551 336");end=part.index('    # Same curtain',start)
part=part[:start]+"        if variant!='collected':\n"+''.join('    '+line if line.strip() else line for line in part[start:end].splitlines(True))+part[end:]
exec(part,namespace)
namespace['room']('revealed',True)
namespace['room']('solved',True)

namespace['room']('collected',True)
