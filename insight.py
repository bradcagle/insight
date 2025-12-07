import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
import requests
import time

class Insight:
	def __init__(self, host, username, password):
		self.host = host.rstrip("/")
		self.username = username
		self.password = password
		self.verify_ssl = False
		self.session_token = None
		self.session = requests.Session()
		self.login()

	def login(self):
		url = f"{self.host}/auth"
		body = f"username={self.username}&password={self.password}"

		headers = {
			"Content-Type": "text/plain;charset=UTF-8",
			"Sec-Fetch-Dest": "empty",
			"Sec-Fetch-Mode": "cors",
			"Sec-Fetch-Site": "same-origin",
 		}

		response = self.session.post(url, data=body, headers=headers, verify=self.verify_ssl)
		response.raise_for_status()

		data = response.json()
		self.session_token = data.get("session")

		if not self.session_token:
			raise ValueError("Login failed: no session token received")

		print("Logged in. Session token:", self.session_token)

	def _headers(self, extra=None):
		base = {
			"authtoken": self.session_token,
			"Sec-Fetch-Dest": "empty",
			"Sec-Fetch-Mode": "cors",
			"Sec-Fetch-Site": "same-origin",
		}
		if extra:
			base.update(extra)
		return base

	def get(self, endpoint, headers=None, **kwargs):
		url = f"{self.host}{endpoint}"
		return self.session.get(
			url,
			headers=self._headers(headers),
			verify=self.verify_ssl,
			**kwargs
		)

	def post(self, endpoint, data=None, json=None, headers=None, **kwargs):
		url = f"{self.host}{endpoint}"
		return self.session.post(
			url,
			data=data,
			json=json,
			headers=self._headers(headers),
			verify=self.verify_ssl,
			**kwargs
		)




dev = Insight( host="https://192.168.0.137", username="Admin", password="Admin123" )

# Bunch of different vars we can request
#resp = dev.post("/vars", data="name=/SYS/GRID_NET/P,/SYS/GRID/V,/SYS/GRID_IN/ACTIVE_LIFETIME,/SYS/GRID_OUT/ACTIVE_LIFETIME,/SYS/GEN/P,/SYS/GEN/ACTIVE_LIFETIME,/SYS/INV_GRID/P,/SYS/INVCHG_GRID/P,/SYS/INVCHG_BATT/P,/SYS/INVCHG_LOAD/P,/SYS/LOAD/P,/SYS/LOAD/ACTIVE_LIFETIME,/SYS/LOAD/P_MIN,/SYS/MLT_LOAD/P,/SYS/LSYS/MULTI_CLUSTER_MODE,/SYS/INV_LOAD/P,/SYS/BATT/P,/SYS/BATT1/V,/SYS/BATT1/P,/SYS/BATT1/SOC,/SYS/BATT2/V,/SYS/BATT2/P,/SYS/BATT2/SOC,/SYS/BATT3/V,/SYS/BATT3/P,/SYS/BATT3/SOC,/SYS/BATT4/V,/SYS/BATT4/P,/SYS/BATT4/SOC,/SYS/BATT5/V,/SYS/BATT5/P,/SYS/BATT5/SOC,/SYS/PV/P,/SYS/PV/V,/SYS/AC_PV/P,/SYS/AC1/AC1_PORT_CONN,/SYS/AC/AC_PRIORITY,/SCB/DEVSERVER/COUNTER,[919032]/XW/LPHD/FGA,[33751040]/BMS/ASSOC/CFG_DC_INPUT_OUTPUT")
#print(resp.text)

# Just grab the SOC right now
resp = dev.post("/vars", data="name=/SYS/BATT1/SOC")
json = resp.json()
print("SOC: %s%%" % json.get("values")[0].get("value") )
#print(resp.text)

# Must logout when done, or we'll hit max active users
resp = dev.post("/logout", data=" ")
print(resp.text)
