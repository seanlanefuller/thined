#!/usr/bin/env python3
import argparse
from web_server import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Thined - Tiny BASIC Web Editor')
    parser.add_argument('-p', '--port', type=int, default=8088, help='Port to run the server on (default: 8080)')
    parser.add_argument('-d', '--dir', type=str, default='.', help='Root directory for editing files (default: current directory)')
    parser.add_argument('-a', '--auth', type=str, default='admin:admin', help='Basic Auth credentials (user:password)')
    args = parser.parse_args()
    
    run(port=args.port, root_dir=args.dir, auth=args.auth)
