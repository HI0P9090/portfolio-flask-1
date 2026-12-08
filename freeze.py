import warnings

from flask_frozen import Freezer, MissingURLGeneratorWarning
from app import app

app.config['FREEZER_RELATIVE_URLS'] = True
app.config['FREEZER_DESTINATION'] = 'docs'
app.config['FREEZER_REMOVE_EXTRA_FILES'] = True
app.config['FREEZER_DESTINATION_IGNORE'] = ['.nojekyll', 'CNAME']
app.config['FREEZER_STATIC_IGNORE'] = ['admin.css', 'uploads/*']

warnings.simplefilter('ignore', MissingURLGeneratorWarning)

# Only export the public page. The admin side is never exported.
freezer = Freezer(app, with_no_argument_rules=False, log_url_for=False)


@freezer.register_generator
def public_pages():
    yield '/'


if __name__ == '__main__':
    freezer.freeze()
    open('docs/.nojekyll', 'a').close()
    print('Done! Upload the docs/ folder.')
