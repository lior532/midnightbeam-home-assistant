(() => {
      const token = location.hash.slice(1);
      history.replaceState(null, '', location.pathname);
      const video = document.getElementById('video');
      const status = document.getElementById('status');
      const he = (navigator.language || '').toLowerCase().startsWith('he');
      const tr = (english, hebrew) => he ? hebrew : english;
      if (he) {
        document.documentElement.lang = 'he'; document.documentElement.dir = 'rtl';
        document.getElementById('title').textContent = 'סריקת קוד QR של MidnightBeam';
        document.getElementById('instructions').textContent = 'פתחו את מסך הצימוד בטלוויזיה, הפעילו את המצלמה וכַּוונו אותה אל קוד ה־QR.';
        document.getElementById('start').textContent = 'הפעלת המצלמה';
        document.getElementById('stop').textContent = 'עצירת המצלמה';
      }
      let stream, running = false, generation = 0;
      const stop = () => { generation++; running = false; if (stream) stream.getTracks().forEach(t => t.stop()); stream = null; video.srcObject = null; video.hidden = true; };
      window.addEventListener('pagehide', stop);
      document.getElementById('stop').addEventListener('click', stop);
      document.getElementById('start').addEventListener('click', async () => {
        if (!token || !window.isSecureContext || !navigator.mediaDevices?.getUserMedia || !('BarcodeDetector' in window)) {
          status.textContent = tr('Camera scanning is unavailable in this browser. Return to Home Assistant and use PIN pairing.', 'סריקת מצלמה אינה זמינה בדפדפן זה. חזרו ל־Home Assistant והשתמשו בצימוד באמצעות קוד.'); return;
        }
        stop();
        const current = generation;
        try {
          const detector = new BarcodeDetector({formats: ['qr_code']});
          const opened = await navigator.mediaDevices.getUserMedia({video: {facingMode: {ideal: 'environment'}}, audio: false});
          if (current !== generation) { opened.getTracks().forEach(t => t.stop()); return; }
          stream = opened;
          video.srcObject = stream; video.hidden = false; running = true; await video.play();
          status.textContent = tr('Point the camera at the TV QR code.', 'כוונו את המצלמה לקוד ה־QR בטלוויזיה.');
          while (running) {
            const codes = await detector.detect(video);
            if (codes.length) {
              const link = codes[0].rawValue; stop();
              status.textContent = tr('Pairing...', 'מתבצע צימוד...');
              const response = await fetch('/api/midnightbeam/scan', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({token, link}), cache: 'no-store', credentials: 'same-origin', redirect: 'error'});
              if (!response.ok) throw new Error('Pairing failed');
              status.textContent = tr('Scan complete. Return to Home Assistant to finish.', 'הסריקה הושלמה. חזרו ל־Home Assistant להשלמת הצימוד.');
              window.close(); return;
            }
            await new Promise(resolve => setTimeout(resolve, 250));
          }
        } catch (_) { stop(); status.textContent = tr('Unable to scan or pair. Return to Home Assistant and try again or use PIN pairing.', 'לא ניתן לסרוק או לצמד. חזרו ל־Home Assistant ונסו שוב או השתמשו בקוד הצימוד.'); }
      });
    })();
