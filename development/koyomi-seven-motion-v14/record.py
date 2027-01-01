from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import subprocess as sp,json,socket
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path not in ['/space.html','/record.js','/solid.js','/move.js','/landmarks.js','/figure.js','/anchors.js','/timing.js']:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type','text/html' if self.path.endswith('html') else 'text/javascript');self.end_headers()
  data=Path(self.path[1:]).read_bytes()
  if self.path=='/space.html':data+=b'<script src=record.js></script>'
  self.wfile.write(data)
 def do_POST(self):
  data=self.rfile.read(int(self.headers['Content-Length']))
  if self.path=='/frame':
   if s.frames in (48,160,284,403,550,750,884):Path(str(s.frames)+'.png').write_bytes(data)
   enc.stdin.write(data);s.frames+=1
  elif self.path=='/done':
   s.diff=json.loads(data)
  self.send_response(200);self.end_headers()
socket.getfqdn=lambda s:s
s=HTTPServer(('127.0.0.1',0),Handler);s.frames=0;s.diff=None;s.timeout=15
enc=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-vcodec','png','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-movflags','+faststart','space.mp4'],stdin=sp.PIPE)
p=sp.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--disable-background-networking','--user-data-dir='+str(Path.cwd()/'vidprofile'),'http://127.0.0.1:%d/space.html'%s.server_port],stderr=sp.DEVNULL)
try:
 while s.diff is None and p.poll() is None:s.handle_request()
finally:
 p.terminate();p.wait();enc.stdin.close();enc.wait();s.server_close()
print(s.frames,s.diff)
assert s.frames==s.diff==950 and not enc.returncode
