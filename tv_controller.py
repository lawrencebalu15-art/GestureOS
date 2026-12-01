
import urllib.request
import xml.etree.ElementTree as ET


class ToshibaTVController:
    def __init__(self, ip="192.168.1.10"):
        self.endpoint = f"http://{ip}:38400/upnp/control/mingusrcr"
        self.service = (
            "urn:schemas-upnp-org:service:RenderingControl:1"
        )

    def _send(self, action, arguments):
        args = "".join(
            f"<{key}>{value}</{key}>"
            for key, value in arguments.items()
        )

        body = f"""<?xml version="1.0" encoding="utf-8"?>
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"
 s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">
<s:Body>
<u:{action} xmlns:u="{self.service}">
{args}
</u:{action}>
</s:Body>
</s:Envelope>"""

        request = urllib.request.Request(
            self.endpoint,
            data=body.encode(),
            headers={
                "Content-Type": 'text/xml; charset="utf-8"',
                "SOAPACTION": f'"{self.service}#{action}"'
            },
            method="POST"
        )

        with urllib.request.urlopen(request, timeout=5) as response:
            return ET.fromstring(response.read())

    def get_volume(self):
        root = self._send("GetVolume", {
            "InstanceID": 0,
            "Channel": "Master"
        })

        for element in root.iter():
            if element.tag.endswith("CurrentVolume"):
                return int(element.text)

        return None

    def set_volume(self, volume):
        volume = max(0, min(100, int(volume)))

        self._send("SetVolume", {
            "InstanceID": 0,
            "Channel": "Master",
            "DesiredVolume": volume
        })

        return self.get_volume()

    def get_mute(self):
        root = self._send("GetMute", {
            "InstanceID": 0,
            "Channel": "Master"
        })

        for element in root.iter():
            if element.tag.endswith("CurrentMute"):
                return element.text == "1"

        return None

    def set_mute(self, muted):
        self._send("SetMute", {
            "InstanceID": 0,
            "Channel": "Master",
            "DesiredMute": int(bool(muted))
        })

        return self.get_mute()


if __name__ == "__main__":
    tv = ToshibaTVController()

    print("Toshiba TV Controller")
    print("---------------------")
    print("Volume:", tv.get_volume())
    print("Muted:", tv.get_mute())

    print("\nAvailable methods:")
    print("tv.set_volume(30)")
    print("tv.set_mute(True)")
    print("tv.set_mute(False)")

