# Handles scraping of packets and updating the database with them
# Thanks to this solution https://github.com/secdev/scapy/issues/989#issuecomment-352422415
# NOTE: Python interpreter needs raw packet capability for this to work, otherwise it'll error out. This is only doable on linux
# TODO: Promiscuous mode

import mariadb
import datetime
import os
from scapy.all import sniff, IP, TCP, UDP, ICMP, conf

db_host = os.environ.get('DB_HOST')
if not db_host:
    raise Exception("DB_HOST environment variable not set")

DB_CONFIG = {
    'host': db_host,
    'port': 3306,
    'user': 'ad',
    'password': 'ad',
    'database': 'anomaly_detector'
}

def packet_callback(packet):
    if IP in packet:
        record_packet(packet)

# Check if an ip is local
def is_local(ip):
    return ip.startswith('10.') or ip.startswith('192.168') or ip.startswith("172.16")

# Needs a new database connection to keep things thread safe
# Only records traffic originating from local addresses
# TODO: Clean this up a little
# TODO: Look into persistent connection
def record_packet(packet):
    global db
    if not db: return
    interface = str(packet.sniffed_on)
    packet_type = None
    protocol = int(packet.proto)
    src = str(packet[IP].src)
    if not is_local(src): return
    dst = str(packet[IP].dst)
    sport = None
    dport = None
    # TODO: More packet types?
    if TCP in packet:
        packet_type = "TCP"
        sport = packet[TCP].sport
        dport = packet[TCP].dport
    elif UDP in packet:
        packet_type = "UDP"
        sport = packet[UDP].sport
        dport = packet[UDP].dport
    elif ICMP in packet:
        packet_type = "ICMP"
        sport = packet[ICMP].sport
        dport = packet[ICMP].dport
    sport = int(sport) if sport else None
    dport = int(dport) if dport else None
    length = int(packet.len)
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cur = db.cursor()
    cur.execute("INSERT INTO packets (id, interface, type, protocol, src, dst, sport, dport, length, timestamp) VALUES((?), (?), (?), (?), (?), (?), (?), (?), (?), (?))", (
               None,
               interface,
               packet_type,
               protocol,
               src,
               dst,
               sport,
               dport,
               length,
               timestamp
            ))
    cur.close()
    db.commit()


conf.sniff_promisc = True
db = mariadb.connect(**DB_CONFIG)
print("sniffing...")
sniff(prn=packet_callback, store=0)
