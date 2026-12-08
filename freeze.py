from flask_frozen import Freezer
from app import app

app.config['FREEZER_RELATIVE_URLS'] = True
app.config['FREEZER_DESTINATION'] = 'docs'

app.config['FREEZER_IGNORE_ENDPOINTS'] = [
    rule.endpoint
    for rule in app.url_map.iter_rules()
    if rule.rule.startswith('/admin')
]

freezer = Freezer(app)

if __name__ == '__main__':
    freezer.freeze()