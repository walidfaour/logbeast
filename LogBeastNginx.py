##	LogBeast - Nginx Log Parser
##	Initial Release - Genesis Release
##	Version 1.0
##	Supported features:
##		-User Agent Detection: Extraction of Device Type, Operation System and Browser with its version
##		-Parsing Nginx access log files (combined format)
##		-Using ipinfo API: Get ISP, Country and City.
##		-Generate the output to a CSV File

from user_agents import parse
import os
import requests
import unicodedata
import ipinfo
import sys
import ipaddress
import re

reload(sys)
sys.setdefaultencoding('utf8')
files = os.listdir('.')
access_token = 'b2ba9e0db7fe5f'
handler = ipinfo.getHandler(access_token)

# Regular expression to parse nginx combined log format
# Format: IP - - [datetime] "REQUEST" status size "referer" "user-agent"
nginx_pattern = r'^(\S+) - \S+ \[([^\]]+)\] "([^"]*)" \d+ \d+ "[^"]*" "([^"]*)"'

for i in range(0,len(files)):
	# Skip the script itself and output file
	if files[i] == 'LogBeastNginx.py' or files[i] == 'LogBeastNginx.csv' or files[i] == 'LogBeast.py' or files[i] == 'LogBeast.csv':
		continue

	# Skip non-log files (common extensions to ignore)
	if files[i].endswith(('.py', '.csv', '.jpg', '.jpeg', '.png', '.gif', '.md')):
		continue

	try:
		f = open(files[i],'r')
		print "Processing file: " + files[i]

		for line in f:
			# Skip empty lines
			if not line.strip():
				continue

			# Parse the nginx log line
			match = re.match(nginx_pattern, line)
			if not match:
				continue

			# Extract fields
			ip = match.group(1)
			datetime = match.group(2)
			request = match.group(3)
			ua_string = match.group(4)

			# Extract URL from request (format: "GET /path HTTP/1.1")
			request_parts = request.split(' ')
			if len(request_parts) >= 2:
				url = request_parts[1]
			else:
				url = '-'

			# Convert IP to unicode
			ip = unicode(ip,"utf-8")

			# Skip private IP addresses
			try:
				if ipaddress.ip_address(ip).is_private == True:
					continue
			except:
				continue

			# Skip if IP is missing
			if ip == '-':
				continue

			# Get geolocation details
			try:
				details = handler.getDetails(ip)
			except:
				continue

			# Parse user agent
			user_agent = parse(ua_string)

			# Extract ISP
			isp = details.org
			if isp == None:
				continue
			if ',' in isp:
				isp = isp.replace(",", ".")

			# Extract country
			country = details.country_name
			if ',' in country:
				country = country.replace(',','.')

			# Extract region
			region = details.region
			if ',' in region:
				region = region.replace(',','.')

			# Write to CSV
			g = open('LogBeastNginx.csv','a+')
			isp = unicodedata.normalize('NFKD', isp).encode('ascii', 'ignore')
			print repr(isp)
			g.write(datetime + ',' + ip + ',' + str(user_agent) + ',' + isp + ',' + country + ',' + region + ',' + url + '\n')
			g.close()

		f.close()
		print "Completed processing: " + files[i]

	except Exception as e:
		print "Error processing file " + files[i] + ": " + str(e)
		continue

print "\nNginx log analysis complete! Results saved to LogBeastNginx.csv"
