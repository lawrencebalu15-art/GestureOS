
import urllib.request
import xml.etree.ElementTree as ET

TV_IP = "192.168.1.10"
PORT = 38400

ENDPOINT = (
    f"http://{TV_IP}:{PORT}/upnp/control/mingusrcr"
)

SERVICE = (
    "urn:schemas-upnp-org:service:RenderingControl:1"
)

def send_command(action, arguments):
    body_args = "".join(
        f"<{key}>{value}</{key}>"
        for key, value in arguments.items()
    )

    body = f"""<?xml version="1.0" encoding="utf-8"?>
<s:Envelope
 xmlns:s="http://schemas.xmlsoap.org/soap/envelope/"
 s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">
 <s:Body>
  <u:{action} xmlns:u="{SERVICE}">
   {body_args}
  </u:{action}>
 </s:Body>
</s:Envelope>"""

    request = urllib.request.Request(
        ENDPOINT,
        data=body.encode("utf-8"),
        headers={
            "Content-Type": 'text/xml; charset="utf-8"',
            "SOAPACTION": f'"{SERVICE}#{action}"'
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            result = response.read()
            root = ET.fromstring(result)

            for element in root.iter():
                if element.tag.endswith("CurrentVolume"):
                    return f"Current Volume: {element.text}"
                if element.tag.endswith("CurrentMute"):
                    return f"Muted: {element.text}"

            return result.decode("utf-8")

    except Exception as error:
        return f"Error: {error}"


print("Testing Toshiba TV volume service...\n")

print("Volume:", send_command(
    "GetVolume",
    {"InstanceID": 0, "Channel": "Master"}
))

print("Mute:", send_command(
    "GetMute",
    {"InstanceID": 0, "Channel": "Master"}
))
