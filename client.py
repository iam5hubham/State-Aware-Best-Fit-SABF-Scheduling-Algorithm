#!/Users/stark/comp8110-2025-s2-assignment-2-iam5hubham-4/client.py
# Job Scheduler for Assignment 2
import socket
import sys
 

BUFFER_SIZE = 8192
PORT = 50000

class Server:
    """store server related info""" 
    def __init__(self, sv_type, sv_id, cr_state, start_time, cores, memory, disk, w_jobs, r_jobs):
        # Identity 
        self.sv_type = sv_type
        self.sv_id = sv_id
        
        # Status 
        self.current_state = cr_state
        self.start_time = int(start_time)
        
        # Hardware 
        self.num_cores = int(cores)
        self.memory = int(memory)
        self.disk = int(disk)
        
        # Job 
        self.waiting_jobs = int(w_jobs)
        self.running_jobs = int(r_jobs)


class JobScheduler:
    
    def __init__(self, port=PORT): 
        self.port = port
        self.sock = None
    
    def connect(self):   
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(2)  # 2 seconds timeout
        try:
            self.sock.connect(("localhost", self.port))
        except Exception as error:
            print(f"Connection failed: {error}")
            sys.exit(1)
    
    def send(self, message):
        #newline char to indicate end of msg
        newline_char = "\n"  
        compl_message = message + newline_char
        encoding_format = "utf-8"
        message_in_bytes = compl_message.encode(encoding_format)
        self.sock.sendall(message_in_bytes) # Send all bytes to the server
    
    def receive(self):  
        data = b''
        try:
            while True:
                chunk = self.sock.recv(BUFFER_SIZE) #receive data in chunks
                if not chunk:
                    break
                data += chunk
                
                message_complt = b'\n' in chunk and len(chunk) < BUFFER_SIZE #check complete msg
                if message_complt:
                    break
        except socket.timeout:
            pass
        
        text_msg = data.decode().strip()
        return text_msg
    
    def handshake(self):  
        self.send("HELO")  
        response = self.receive()
        if response != "OK":
            print("Handshake failed")
            sys.exit(1)
        
        self.send("AUTH 48929387") 
        response = self.receive()
        if response != "OK":
            print("Auth failed")
            sys.exit(1)

    def get_capable(self, cores, memory, disk): 
       
        request_message = f"GETS Capable {cores} {memory} {disk}" 
        self.send(request_message)
        response = self.receive()
        
        if not response.startswith("DATA"): #check valid response
            return []
        self.send("OK") 
        data = self.receive()
        self.send("OK")
        self.receive()  # final dot from server
    
        servers = [] #list to store capable servers
        
       
        if data and data != '.':  #check data not empty
            lines = data.strip().split('\n')
            
            for line in lines:
                if not line or line == '.': #skip empty lines
                    continue
                
                parts = line.split()  # get individual values

                min_parts = 9
                if len(parts) >= min_parts:
                    # parts[0]=type, parts[1]=id, parts[2]=state, etc.
                    server = Server(parts[0], int(parts[1]), parts[2], parts[3],
                                  parts[4], parts[5], parts[6], parts[7], parts[8])
                    
                    # Add this server to our list
                    servers.append(server)
        
        return servers

    def schedule(self, job_id, server_type, server_id):
        msg = f"SCHD {job_id} {server_type} {server_id}"
        self.send(msg) 
        response = self.receive()  
        
        success = (response == "OK")  # server "OK"
        
        return success
    
    
    def calculate_waste(self, server, cores, memory, disk):  
        """Calculate resource waste for a server-job pair"""

        high_waste  = float('inf') # high waste value
       #if sv cant handle job, return high waste
        if server.num_cores < cores:
            return high_waste  # Not enough cores
        
        if server.memory < memory:
            return high_waste  # Not enough mem
        
        if server.disk < disk:
            return high_waste # Not enough space 
      
    # (what server has - what job needs) / what server has   

        core_left = server.num_cores - cores # cores waste
        core_waste = core_left / server.num_cores

        mem_left = server.memory - memory #memory waste
        mem_waste = mem_left / server.memory

        disk_left = server.disk - disk #disk waste
        disk_waste = disk_left / server.disk
        
        total_waste = core_waste + mem_waste + disk_waste
        
        return total_waste
    

    def find_bf(self, servers, cores, memory, disk): 
        if not servers:
            return None  
        best_server = None   #tracks best server
        lowest_waste = float('inf')   # high waste
        
        for server in servers: 
            waste = self.calculate_waste(server, cores, memory, disk) #calculate waste
            
            if waste < lowest_waste:  #if better than current best
                lowest_waste = waste
                best_server = server
        
        # Return the best sv with least waste
        if best_server:
            return best_server
        else:
            return servers[0]  # Backup: return first server
        
    def pick_server(self, cores, memory, disk):
        """Pick best server based on what state it's in"""

        capable_servers = self.get_capable(cores, memory, disk) #get capable servers 
        if not capable_servers:
            return None, None
        
        # Make lists for different server types
        idle_servers = []     
        active_servers = []
        inactive_servers = []
        booting_servers = []

        for server in capable_servers:   #categorize servers by state
            server_state = server.current_state
            
            if server_state == 'idle': 
                idle_servers.append(server)
            elif server_state == 'active':
                if server.waiting_jobs == 0: 
                    #verify active server can handle job
                    if (server.num_cores >= cores and
                        server.memory >= memory and
                        server.disk >= disk):
                        active_servers.append(server) 
                
            elif server_state == 'inactive':
                inactive_servers.append(server)
            elif server_state == 'booting':
                booting_servers.append(server)
        
        ready_servers = idle_servers + active_servers #ready to use servers
        
        if len(ready_servers) > 0:
            # Find the best one
            best_server = self.find_bf(ready_servers, cores, memory, disk)
            if best_server:
                server_type = best_server.sv_type
                server_id = best_server.sv_id
                return server_type, server_id
        
        if len(inactive_servers) > 0:  # If no ready servers, try inactive ones
            best_server = self.find_bf(inactive_servers, cores, memory, disk)
            if best_server:
                return best_server.sv_type, best_server.sv_id
        
        
        if len(booting_servers) > 0: # If no inactive servers, try booting ones
            best_server = self.find_bf(booting_servers, cores, memory, disk)
            if best_server:
                return best_server.sv_type, best_server.sv_id
        
        if len(capable_servers) > 0: # pick the first capable server
            first_server = capable_servers[0]
            return first_server.sv_type, first_server.sv_id
        
        return None, None

    def run(self): 
        """Main method"""
        self.connect()
        self.handshake()
    
        #loop until all jobs done
        while True:
            self.send("REDY") # sv ready for job
            response = self.receive()
            
            if response == "NONE": #all jobs done
                break  

            new_job = response.startswith("JOBN") 
            preempted_job = response.startswith("JOBP") 

            if new_job or preempted_job:
                # Split the message into parts
                parts = response.split()
                job_id = int(parts[1])     
                cores = int(parts[3])       
                memory = int(parts[4])      
                disk = int(parts[5])       

                server_type, server_id = self.pick_server(cores, memory, disk)
                has_svtype = server_type != None 
                has_svid = server_id != None
                if has_svtype and has_svid:
                    self.schedule(job_id, server_type, server_id)
                    
                    
        self.send("QUIT") 
        self.receive()
        self.sock.close()

if __name__ == "__main__": 
    scheduler = JobScheduler()
    scheduler.run()
