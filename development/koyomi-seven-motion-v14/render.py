from http.server import BaseHTTPRequestHandler,HTTPServer
from pathlib import Path
import subprocess as sp,json,socket
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  if self.path not in ['/movie.html','/move.js','/landmarks.js','/figure.js','/anchors.js','/timing.js']:return self.send_error(404)
  self.send_response(200);self.send_header('Content-Type','text/html' if self.path.endswith('html') else 'text/javascript');self.end_headers()
  self.wfile.write(Path(self.path[1:]).read_bytes())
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
enc=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-vcodec','png','-i','-','-pix_fmt','rgb24','-c:v','libx264rgb','-preset','veryfast','-crf','0','seven-rgb.mp4'],stdin=sp.PIPE)
p=sp.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless','--disable-gpu','--disable-background-networking','--user-data-dir='+str(Path.cwd()/'vidprofile'),'http://127.0.0.1:%d/movie.html'%s.server_port],stderr=sp.DEVNULL)
try:
 while s.diff is None and p.poll() is None:s.handle_request()
finally:
 p.terminate();p.wait();enc.stdin.close();enc.wait();s.server_close()
print(s.frames,s.diff)
Path('pixels.json').write_text(json.dumps(dict(area=[0,460,362,83],frames_including_endpoint=957,changed_pixels=s.diff))+'\n')
assert s.frames==950 and s.diff==[0]*8 and not enc.returncode
