"""스크린샷 (mss)."""
import base64
import io
from typing import Dict


def capture() -> Dict:
    """현재 화면 스크린샷 (PNG base64)."""
    try:
        import mss
        with mss.mss() as sct:
            img = sct.grab(sct.monitors[1])  # 주 모니터
            buf = io.BytesIO()
            from PIL import Image
            Image.frombytes("RGB", img.size, img.rgb).save(buf, format="PNG")
            return {
                "name": "screenshot.png",
                "size": buf.tell(),
                "data_b64": base64.b64encode(buf.getvalue()).decode(),
            }
    except ImportError:
        return {"error": "mss/PIL not installed"}
    except Exception as e:
        return {"error": str(e)}
