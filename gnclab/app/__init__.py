"""gnclab home screen: a page for the daily loop, served next to JupyterLab.

``gnclab app`` opens it. See ``gnclab.app.server`` for the routes and
``gnclab.app.api`` for the data it shows.
"""

from gnclab.app.server import (_jupyter_server_extension_points,  # noqa: F401
                               _load_jupyter_server_extension, launch)
