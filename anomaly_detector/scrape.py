# Handles scraping of packets and updating the database with them
# Thanks to this solution https://github.com/secdev/scapy/issues/989#issuecomment-352422415
# NOTE: Python interpreter needs raw packet capability for this to work, otherwise it'll error out. This is only doable on linux
# TODO: Buffer writes to sqlite
# TODO: Promiscuous mode

import threading
import sqlite3
import mariadb
import datetime
from scapy.all import sniff, IP, TCP, UDP, ICMP
from flask import current_app

stop_event = threading.Event()
db = None

def packet_callback(packet):
    if IP in packet:
        record_packet(packet)
        pass

def _sniff(app_context, e):
    app_context.push()
    sniff(prn=packet_callback, stop_filter=lambda p: e.is_set(), store=0)

sniff_thread = None
def start_sniffing(app):
    global sniff_thread
    global db
    sniff_thread = threading.Thread(target=_sniff, args=(app.app_context(), stop_event,))
    #db = mariadb.connect(
    #    user="root",
    #    host="localhost",
    #    database="anomaly_detector"
    #)
    db = mariadb.connect(**app.config['DATABASE'])
    # Keep if from getting mad at me for spawning a thread
    sniff_thread.start()

def stop_sniffing():
    global stop_event
    global sniff_thread
    global db
    if db: db.close()
    if not sniff_thread:
        return
    stop_event.set()
    # TODO: Is this necessary?
    while True:
        sniff_thread.join(2)
        if not sniff_thread.is_alive():
            break

# Needs a new database connection to keep things thread safe
# TODO: Look into persistent connection
def record_packet(packet):
    global db
    if not db: return
    interface = str(packet.sniffed_on)
    packet_type = None
    protocol = int(packet.proto)
    src = str(packet[IP].src)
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
    #db = sqlite3.connect(current_app.config['DATABASE'], detect_types=sqlite3.PARSE_DECLTYPES)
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
    #cur.execute("SELECT * FROM packets")
    #print(cur.fetchall()[-1])
    cur.close()
    db.commit()
