from core import app
from core.helpers.json import to_json, json_formater
from core.helpers.raise_error import raise_error

from core.models.cms.interface import Interface
from core.models.cms.page import Page
from core.models.hotels.hotel import Hotel

from config.redirects import redirects

from flask import request, abort, redirect
from flask import render_template, json

from cachelib.simple import SimpleCache

import os


app.caches['/errors'] = SimpleCache(default_timeout=600)

@app.errorhandler(404)
def not_found(error):


	if 'application/json' in request.headers.get('Accept', ''):
		return raise_error('server', 'not_found', 404, no_abort=True)

	else:
		try:
			path = request.path 
			if path.endswith('/'):
				return redirect(redirects[path[:-1]])
			else:
				return redirect(redirects[request.path])

		except KeyError:
			cached_template = app.caches['/errors'].get(request.path)
			if cached_template is None or app.config['DEBUG']:
				response = {
					'interface': Interface.get(),
					'pages': Page.list(),
					'hotels': Hotel.list(),
					'current_path': request.path,
					'debugging': app.config['DEBUG']
				}
				response['interface_json'] = json.dumps(response['interface'], sort_keys=False, default=json_formater)
				response['lang_route'] = '/'

				render = render_template('errors/' + str(error.code) + '.html', **response)
				app.caches['/errors'].set(request.path, render, timeout=0)
				return render, error.code

			else:
				return cached_template, error.code

