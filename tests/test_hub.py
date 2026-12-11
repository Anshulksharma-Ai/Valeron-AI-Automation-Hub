import json, tempfile, unittest, shutil, subprocess
from pathlib import Path
from datetime import datetime, timezone
from PIL import Image, ImageChops
from valeron.hub import mark, watermark, inspect_templates, rank_trends, make_draft

class HubTest(unittest.TestCase):
    def test_image_and_draft(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t); source=d/'in.png'; Image.new('RGB',(720,1280),'#607080').save(source)
            out=d/'out.png'; watermark(source,out)
            with Image.open(source) as a, Image.open(out) as b:
                self.assertEqual(a.size,b.size); self.assertIsNotNone(ImageChops.difference(a,b).getbbox())
            with self.assertRaises(FileExistsError): watermark(source,out)
            record=make_draft(source,'Test','instagram',d/'draft')
            self.assertFalse(record['publication_approved']); self.assertTrue((d/'draft/branded.png').is_file())
    def test_inventory(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t); (d/'template.json').write_text(json.dumps({'name':'test','nodes':[{'type':'n8n-nodes-base.httpRequest','credentials':{'test':{}}}]})); (d/'other.json').write_text('{}')
            result=inspect_templates(d); self.assertEqual(len(result),1); self.assertEqual(len(result[0]['review_flags']),2)
    def test_trends(self):
        dt=datetime.now(timezone.utc).isoformat(); a={'title':'Example','source_url':'https://example.com','observed_at':dt,'relevance':5,'evidence':4}
        self.assertEqual(len(rank_trends([a,a])),1); self.assertGreater(rank_trends([a])[0]['score'],4)
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg needed')
    def test_video(self):
        with tempfile.TemporaryDirectory() as t:
            d=Path(t); source=d/'in.mp4'; dest=d/'out.mp4'
            subprocess.run(['ffmpeg','-loglevel','error','-f','lavfi','-i','color=c=blue:s=360x640:d=0.5:r=12','-c:v','libx264','-pix_fmt','yuv420p',str(source)],check=True)
            watermark(source,dest); self.assertGreater(dest.stat().st_size,0)
            data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dest)])); self.assertEqual(data['streams'][0]['width'],360)
if __name__=='__main__': unittest.main()
