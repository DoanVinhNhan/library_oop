import logging
import os
from app.infrastructure.lending_facade import LendingFacade
from app.services.return_service import ReturnService

class LogParser:
    """
    Parses offline transaction logs.
    Format: COMMAND TIMESTAMP BARCODE MEMBER_ID
    Example: CHECKOUT 2023-10-01T10:00:00 BOOK-1 MEM-1
    """
    def parse_line(self, line):
        parts = line.strip().split(' ')
        if len(parts) < 3:
            return None
        return {
            'command': parts[0],
            'timestamp': parts[1],
            'barcode': parts[2],
            'member_id': parts[3] if len(parts) > 3 else None
        }

class TransactionLogger:
    def __init__(self, log_file='sync.log'):
        logging.basicConfig(filename=log_file, level=logging.INFO)
    
    def log_success(self, line):
        logging.info(f"SUCCESS: {line}")
        
    def log_error(self, line, error):
        logging.error(f"ERROR: {line} | Msg: {error}")

class OfflineController:
    """
    Orchestrates the sync process.
    """
    def __init__(self):
        self.parser = LogParser()
        self.logger = TransactionLogger()
        self.lending = LendingFacade()
        self.returning = ReturnService()

    def process_file(self, file_path):
        if not os.path.exists(file_path):
            return "File not found"
            
        with open(file_path, 'r') as f:
            for line in f:
                data = self.parser.parse_line(line)
                if not data:
                    self.logger.log_error(line, "Invalid Format")
                    continue
                    
                cmd = data['command'].upper()
                if cmd == 'CHECKOUT':
                    _, err = self.lending.checkout_book(data['member_id'], data['barcode'])
                    # Note: We ignoring timestamp override for simplicity, 
                    # ideally Facade accepts optional 'date' override.
                elif cmd == 'CHECKIN':
                    _, err = self.returning.process_return(data['barcode'])
                else:
                    err = "Unknown Command"
                
                if err:
                    self.logger.log_error(line, err)
                else:
                    self.logger.log_success(line)
        return "Sync Completed"
