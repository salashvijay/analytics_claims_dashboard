"""Main application entry point."""

import os
from app import create_app

if __name__ == '__main__':
    app = create_app()
    
    # Configuration
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5002))
    debug = os.getenv('FLASK_DEBUG', 'False') == 'True'
    
    # Run
    if debug:
        app.run(host=host, port=port, debug=True)
    else:
        try:
            from gunicorn.app.base import BaseApplication
            
            class GunicornApp(BaseApplication):
                def __init__(self, app_obj, options=None):
                    self.application = app_obj
                    self.options = options or {}
                    super().__init__()
                
                def load_config(self):
                    for key, value in self.options.items():
                        self.cfg.set(key.lower(), value)
                
                def load(self):
                    return self.application
            
            options = {
                'bind': f'{host}:{port}',
                'workers': int(os.getenv('FLASK_WORKERS', 4)),
                'worker_class': 'sync',
                'timeout': 300,
            }
            
            GunicornApp(app, options).run()
        except ImportError:
            app.run(host=host, port=port, debug=debug, threaded=True)
