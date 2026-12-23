import os


def send_receipt(address, body):
    os.system("echo '" + body + "' | mail -s Receipt " + address)
