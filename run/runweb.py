import json
import cherrypy
import os
from dotenv import load_dotenv
from libs.handler.certificates_handler import CertificatesHandler
from libs.handler.institutions_handler import InstitutionsHandler
from libs.handler.students_handler import StudentsHandler
from libs.handler.permittee_handler import PermitteeHandler
load_dotenv()

class ApiServer(object):
    def __init__(self):
        self.certificates = CertificatesHandler(os.getenv("NETWORK"))
        self.institutions = InstitutionsHandler()
        self.students = StudentsHandler()
        self.permittees = PermitteeHandler()
        origins_str = os.getenv("ALLOWED_ORIGINS", "")
        self.allowed_origins = [origin.strip() for origin in origins_str.split(",") if origin.strip()]

    def jsonify_error(status, message, traceback, version):
        return json.dumps(
            {
                "status": "Failure",
                "status_details": {"message": status, "description": message},
            }
        )

    _cp_config = {"error_page.default": jsonify_error}
    
    def cors():
        request_origin = cherrypy.request.headers.get("Origin", "")
        server = cherrypy.request.app.root
        if request_origin in server.allowed_origins:
            cherrypy.response.headers["Access-Control-Allow-Origin"] = request_origin
            cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
            cherrypy.response.headers["Vary"] = "Origin"

        if cherrypy.request.method == "OPTIONS":
            if request_origin in server.allowed_origins:
                cherrypy.response.headers["Access-Control-Allow-Origin"] = request_origin
                cherrypy.response.headers["Access-Control-Allow-Credentials"] = "true"
            cherrypy.response.headers["Access-Control-Allow-Methods"] = (
                "GET, POST, PATCH, PUT, DELETE, OPTIONS"
            )
            cherrypy.response.headers["Access-Control-Allow-Headers"] = "Content-Type, Authorization, Cookie"
            cherrypy.response.headers["Access-Control-Max-Age"] = "86400"
            cherrypy.response.status = 200
            return b""
        else:
            return None
        
    cherrypy.tools.CORS = cherrypy.Tool("before_finalize", cors)
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def options(self, *args, **kwargs):
        return b""
    
    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def index(self):
        return json.dumps({
            "api": "Enchufate x Genobank.io API",
            "version": "2.0",
            "documentation": "/docs",
            "endpoints": {
                "certificates": "/certificates/[create|delete|get|list]",
                "institutions": "/institutions/[create|delete|update|list]",
                "students": "/students/[create|delete|update|get|list]",
                "permittees": "/permittees/[create|list]"
            }
        }).encode('utf-8')

    @cherrypy.expose
    @cherrypy.config(**{"tools.CORS.on": True})
    def docs(self):
        """API Documentation endpoint"""
        cherrypy.response.headers['Content-Type'] = 'text/html; charset=utf-8'
        html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Enchufate API Documentation</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; line-height: 1.6; }
        h1 { color: #2c3e50; border-bottom: 3px solid #3498db; padding-bottom: 10px; }
        h2 { color: #34495e; margin-top: 30px; border-bottom: 2px solid #ecf0f1; padding-bottom: 5px; }
        h3 { color: #7f8c8d; margin-top: 20px; }
        .endpoint { background: #f8f9fa; border-left: 4px solid #3498db; padding: 15px; margin: 15px 0; border-radius: 4px; }
        .method { display: inline-block; padding: 4px 12px; border-radius: 4px; font-weight: bold; margin-right: 10px; }
        .get { background: #28a745; color: white; }
        .post { background: #007bff; color: white; }
        .put { background: #ffc107; color: black; }
        .delete { background: #dc3545; color: white; }
        code { background: #f4f4f4; padding: 2px 6px; border-radius: 3px; font-family: monospace; }
        pre { background: #2c3e50; color: #ecf0f1; padding: 15px; border-radius: 4px; overflow-x: auto; }
        .note { background: #fff3cd; border-left: 4px solid #ffc107; padding: 10px; margin: 10px 0; }
        .example { background: #d4edda; border-left: 4px solid #28a745; padding: 10px; margin: 10px 0; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background-color: #3498db; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
    </style>
</head>
<body>
    <h1>Enchufate API Documentation</h1>
    <p><strong>Version:</strong> 2.0</p>
    <p><strong>Base URL:</strong> <code>http://127.0.0.1:8081</code></p>
    <p><strong>Network:</strong> Avalanche Fuji Testnet</p>

    <h2>Overview</h2>
    <p>The Enchufate API provides blockchain-based certificate notarization services for academic credentials.
    All certificates are permanently recorded on the Avalanche blockchain and can be verified using QR codes.</p>

    <h2>Authentication</h2>
    <div class="note">
        <strong>Note:</strong> Authentication is required for most endpoints. Include an authorization token in your requests.
    </div>

    <h2>API Endpoints</h2>

    <h3>Root Endpoint</h3>
    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/</strong>
        <p>Returns API version and available endpoints.</p>
        <div class="example">
            <strong>Example Response:</strong>
            <pre>{
  "api": "Enchufate x Genobank.io API",
  "version": "2.0",
  "endpoints": {
    "certificates": "/certificates/[create|delete|get|list]",
    "institutions": "/institutions/[create|delete|update|list]",
    "students": "/students/[create|delete|update|get|list]"
  }
}</pre>
        </div>
    </div>

    <h3>Certificates</h3>

    <div class="endpoint">
        <span class="method post">POST</span>
        <strong>/certificates/create</strong>
        <p>Creates a new certificate and notarizes it on the blockchain.</p>
        <table>
            <tr><th>Parameter</th><th>Type</th><th>Description</th></tr>
            <tr><td>student_id</td><td>string</td><td>Student identifier</td></tr>
            <tr><td>institution_code</td><td>string</td><td>Institution code</td></tr>
            <tr><td>certificate_data</td><td>object</td><td>Certificate details and metadata</td></tr>
        </table>
    </div>

    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/certificates/get</strong>
        <p>Retrieves a specific certificate by ID.</p>
        <table>
            <tr><th>Parameter</th><th>Type</th><th>Description</th></tr>
            <tr><td>certificate_id</td><td>string</td><td>Blockchain transaction ID</td></tr>
        </table>
    </div>

    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/certificates/list</strong>
        <p>Lists all certificates for an institution or student.</p>
        <table>
            <tr><th>Parameter</th><th>Type</th><th>Description</th></tr>
            <tr><td>institution_code</td><td>string</td><td>(Optional) Filter by institution</td></tr>
            <tr><td>student_id</td><td>string</td><td>(Optional) Filter by student</td></tr>
        </table>
    </div>

    <div class="endpoint">
        <span class="method delete">DELETE</span>
        <strong>/certificates/delete</strong>
        <p>Revokes a certificate (marks as invalid, blockchain record remains).</p>
        <table>
            <tr><th>Parameter</th><th>Type</th><th>Description</th></tr>
            <tr><td>certificate_id</td><td>string</td><td>Certificate identifier</td></tr>
        </table>
    </div>

    <h3>Institutions</h3>

    <div class="endpoint">
        <span class="method post">POST</span>
        <strong>/institutions/create</strong>
        <p>Registers a new educational institution.</p>
        <table>
            <tr><th>Parameter</th><th>Type</th><th>Description</th></tr>
            <tr><td>code</td><td>string</td><td>Unique institution code</td></tr>
            <tr><td>name</td><td>string</td><td>Institution name</td></tr>
            <tr><td>legal_representative</td><td>string</td><td>Legal representative name</td></tr>
            <tr><td>rector_signature</td><td>string</td><td>URL to rector signature image</td></tr>
            <tr><td>dean_signature</td><td>string</td><td>URL to dean signature image</td></tr>
            <tr><td>logo</td><td>string</td><td>URL to institution logo</td></tr>
        </table>
    </div>

    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/institutions/list</strong>
        <p>Lists all registered institutions.</p>
    </div>

    <div class="endpoint">
        <span class="method put">PUT</span>
        <strong>/institutions/update</strong>
        <p>Updates institution information.</p>
    </div>

    <div class="endpoint">
        <span class="method delete">DELETE</span>
        <strong>/institutions/delete</strong>
        <p>Removes an institution from the system.</p>
    </div>

    <h3>Students</h3>

    <div class="endpoint">
        <span class="method post">POST</span>
        <strong>/students/create</strong>
        <p>Registers a new student in the system.</p>
        <table>
            <tr><th>Parameter</th><th>Type</th><th>Description</th></tr>
            <tr><td>student_id</td><td>string</td><td>Unique student identifier</td></tr>
            <tr><td>name</td><td>string</td><td>Student full name</td></tr>
            <tr><td>email</td><td>string</td><td>Student email address</td></tr>
            <tr><td>institution_code</td><td>string</td><td>Associated institution</td></tr>
        </table>
    </div>

    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/students/get</strong>
        <p>Retrieves student information by ID.</p>
    </div>

    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/students/list</strong>
        <p>Lists all students, optionally filtered by institution.</p>
    </div>

    <div class="endpoint">
        <span class="method put">PUT</span>
        <strong>/students/update</strong>
        <p>Updates student information.</p>
    </div>

    <div class="endpoint">
        <span class="method delete">DELETE</span>
        <strong>/students/delete</strong>
        <p>Removes a student from the system.</p>
    </div>

    <h3>Permittees</h3>

    <div class="endpoint">
        <span class="method post">POST</span>
        <strong>/permittees/create</strong>
        <p>Grants permissions to authorized personnel.</p>
    </div>

    <div class="endpoint">
        <span class="method get">GET</span>
        <strong>/permittees/list</strong>
        <p>Lists all authorized personnel.</p>
    </div>

    <h2>Blockchain Integration</h2>
    <p><strong>Network:</strong> Avalanche Fuji Testnet (Chain ID: 43113)</p>
    <p><strong>Contract Address:</strong> <code>0x3D604fB023E226a97e9bbD78D29463EF1868500f</code></p>
    <p><strong>Explorer:</strong> <a href="https://testnet.snowtrace.io/" target="_blank">https://testnet.snowtrace.io/</a></p>

    <h2>Error Codes</h2>
    <table>
        <tr><th>Code</th><th>Description</th></tr>
        <tr><td>200</td><td>Success</td></tr>
        <tr><td>400</td><td>Bad Request - Invalid parameters</td></tr>
        <tr><td>401</td><td>Unauthorized - Authentication required</td></tr>
        <tr><td>404</td><td>Not Found - Resource doesn't exist</td></tr>
        <tr><td>500</td><td>Internal Server Error</td></tr>
    </table>

    <h2>Rate Limiting</h2>
    <p>API requests are rate limited to prevent abuse. Current limits:</p>
    <ul>
        <li>10 requests per second per IP address</li>
        <li>Burst allowance: 20 requests</li>
    </ul>

    <h2>Support</h2>
    <p><strong>Email:</strong> hello@genobank.io</p>
    <p><strong>GitHub:</strong> <a href="https://github.com/Genobank/api.enchufate-certificate-generator.py" target="_blank">Repository</a></p>

    <hr>
    <p style="text-align: center; color: #7f8c8d; margin-top: 40px;">
        Enchufate API v2.0 | Powered by GenoBank.io |
        <a href="/">Back to API Root</a>
    </p>
</body>
</html>
        """
        return html.encode('utf-8')


class AppServerManager(object):
    def start(self, port):
        server = ApiServer()
        CONF = {
            "/": {
                "tools.sessions.on": True,
                "tools.response_headers.on": True,
                'tools.response_headers.headers': [('Content-Type', 'application/json')],
                "tools.CORS.on": True,
                "tools.sessions.timeout": 60 * 60 * 24 * 365,
            },
        }
        cherrypy.server.socket_host = "0.0.0.0"
        cherrypy.server.socket_port = port
        cherrypy.server.socket_timeout = 60 * 60 * 24 * 365
        cherrypy.server.max_request_body_size = 0
        cherrypy.quickstart(server, "/", CONF)