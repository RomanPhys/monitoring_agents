from pathlib import Path
import html
s=Path('review_template.html').read_text().replace('__LICENSE__',html.escape(Path('v3/tau2-LICENSE').read_text()))
Path('Telecom_review.html').write_text(s.replace('__CASES__',Path('cache/cases.json').read_text().replace('<',r'\u003c').replace('>',r'\u003e')))
