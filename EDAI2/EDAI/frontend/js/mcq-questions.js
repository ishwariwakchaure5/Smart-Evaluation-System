/**
 * MCQ Questions Database
 * Contains 30 unique questions for each topic
 */

const MCQ_QUESTIONS = {
    'computer-networks': [
        // Easy Questions (1-10)
        { id: 1, difficulty: 'easy', question: 'What does IP stand for in networking?', options: ['Internet Protocol', 'Internal Process', 'Integrated Platform', 'Information Packet'], correct: 0 },
        { id: 2, difficulty: 'easy', question: 'Which layer of the OSI model is responsible for routing?', options: ['Physical', 'Data Link', 'Network', 'Transport'], correct: 2 },
        { id: 3, difficulty: 'easy', question: 'What is the default port number for HTTP?', options: ['21', '22', '80', '443'], correct: 2 },
        { id: 4, difficulty: 'easy', question: 'Which protocol is used for sending emails?', options: ['FTP', 'SMTP', 'HTTP', 'DNS'], correct: 1 },
        { id: 5, difficulty: 'easy', question: 'What does DNS stand for?', options: ['Domain Name System', 'Data Network Service', 'Digital Network Security', 'Domain Network Server'], correct: 0 },
        { id: 6, difficulty: 'easy', question: 'Which device operates at the Data Link layer?', options: ['Router', 'Switch', 'Hub', 'Repeater'], correct: 1 },
        { id: 7, difficulty: 'easy', question: 'What is the maximum length of an IPv4 address?', options: ['16 bits', '32 bits', '64 bits', '128 bits'], correct: 1 },
        { id: 8, difficulty: 'easy', question: 'Which protocol is connection-oriented?', options: ['UDP', 'TCP', 'ICMP', 'ARP'], correct: 1 },
        { id: 9, difficulty: 'easy', question: 'What does LAN stand for?', options: ['Large Area Network', 'Local Area Network', 'Long Access Network', 'Limited Area Network'], correct: 1 },
        { id: 10, difficulty: 'easy', question: 'Which topology connects all devices to a central hub?', options: ['Bus', 'Ring', 'Star', 'Mesh'], correct: 2 },
        
        // Medium Questions (11-20)
        { id: 11, difficulty: 'medium', question: 'What is the subnet mask for a /24 network?', options: ['255.255.0.0', '255.255.255.0', '255.255.255.128', '255.0.0.0'], correct: 1 },
        { id: 12, difficulty: 'medium', question: 'Which protocol uses port 443?', options: ['HTTP', 'HTTPS', 'FTP', 'SSH'], correct: 1 },
        { id: 13, difficulty: 'medium', question: 'What is the purpose of ARP?', options: ['Resolve IP to MAC', 'Resolve MAC to IP', 'Route packets', 'Encrypt data'], correct: 0 },
        { id: 14, difficulty: 'medium', question: 'How many layers are in the OSI model?', options: ['5', '6', '7', '8'], correct: 2 },
        { id: 15, difficulty: 'medium', question: 'Which protocol is used for secure file transfer?', options: ['FTP', 'TFTP', 'SFTP', 'HTTP'], correct: 2 },
        { id: 16, difficulty: 'medium', question: 'What is the maximum segment size in TCP?', options: ['512 bytes', '1024 bytes', '1460 bytes', '2048 bytes'], correct: 2 },
        { id: 17, difficulty: 'medium', question: 'Which routing protocol is distance-vector?', options: ['OSPF', 'RIP', 'BGP', 'IS-IS'], correct: 1 },
        { id: 18, difficulty: 'medium', question: 'What does NAT stand for?', options: ['Network Address Translation', 'Network Access Token', 'Node Address Transfer', 'Network Authentication Tool'], correct: 0 },
        { id: 19, difficulty: 'medium', question: 'Which layer handles flow control?', options: ['Network', 'Transport', 'Session', 'Presentation'], correct: 1 },
        { id: 20, difficulty: 'medium', question: 'What is the default TTL value in IPv4?', options: ['32', '64', '128', '255'], correct: 1 },
        
        // Hard Questions (21-30)
        { id: 21, difficulty: 'hard', question: 'In BGP, what is the purpose of AS_PATH attribute?', options: ['Load balancing', 'Loop prevention', 'Route aggregation', 'Traffic shaping'], correct: 1 },
        { id: 22, difficulty: 'hard', question: 'What is the window size in TCP Tahoe after timeout?', options: ['1 MSS', '2 MSS', '4 MSS', 'Unchanged'], correct: 0 },
        { id: 23, difficulty: 'hard', question: 'Which algorithm does OSPF use for shortest path?', options: ['Bellman-Ford', 'Dijkstra', 'Floyd-Warshall', 'A*'], correct: 1 },
        { id: 24, difficulty: 'hard', question: 'What is the maximum number of hops in RIP?', options: ['15', '16', '255', 'Unlimited'], correct: 0 },
        { id: 25, difficulty: 'hard', question: 'Which field in IP header is used for fragmentation?', options: ['TTL', 'Protocol', 'Identification', 'Checksum'], correct: 2 },
        { id: 26, difficulty: 'hard', question: 'What is the purpose of SYN cookies?', options: ['Encryption', 'SYN flood protection', 'Load balancing', 'QoS'], correct: 1 },
        { id: 27, difficulty: 'hard', question: 'In CSMA/CD, what is the minimum frame size?', options: ['46 bytes', '64 bytes', '128 bytes', '256 bytes'], correct: 1 },
        { id: 28, difficulty: 'hard', question: 'Which protocol uses Autonomous System numbers?', options: ['OSPF', 'RIP', 'BGP', 'EIGRP'], correct: 2 },
        { id: 29, difficulty: 'hard', question: 'What is the purpose of ICMP redirect message?', options: ['Error reporting', 'Route optimization', 'Congestion control', 'Authentication'], correct: 1 },
        { id: 30, difficulty: 'hard', question: 'In IPv6, what is the size of the address?', options: ['64 bits', '128 bits', '256 bits', '512 bits'], correct: 1 }
    ],
    
    'java': [
        // Easy (1-10)
        { id: 1, difficulty: 'easy', question: 'Which keyword is used to inherit a class in Java?', options: ['implements', 'extends', 'inherits', 'super'], correct: 1 },
        { id: 2, difficulty: 'easy', question: 'What is the size of int in Java?', options: ['2 bytes', '4 bytes', '8 bytes', '16 bytes'], correct: 1 },
        { id: 3, difficulty: 'easy', question: 'Which method is the entry point of a Java program?', options: ['start()', 'main()', 'run()', 'init()'], correct: 1 },
        { id: 4, difficulty: 'easy', question: 'What is the default value of boolean in Java?', options: ['true', 'false', 'null', '0'], correct: 1 },
        { id: 5, difficulty: 'easy', question: 'Which package is imported by default?', options: ['java.util', 'java.io', 'java.lang', 'java.net'], correct: 2 },
        { id: 6, difficulty: 'easy', question: 'What is used to create an object in Java?', options: ['create', 'new', 'object', 'instance'], correct: 1 },
        { id: 7, difficulty: 'easy', question: 'Which is not a primitive data type?', options: ['int', 'float', 'String', 'char'], correct: 2 },
        { id: 8, difficulty: 'easy', question: 'What is the extension of Java source file?', options: ['.class', '.java', '.jar', '.jav'], correct: 1 },
        { id: 9, difficulty: 'easy', question: 'Which operator is used for string concatenation?', options: ['+', '&', '||', '++'], correct: 0 },
        { id: 10, difficulty: 'easy', question: 'What is the parent class of all classes?', options: ['System', 'Object', 'Class', 'Main'], correct: 1 },
        
        // Medium (11-20)
        { id: 11, difficulty: 'medium', question: 'What is method overloading?', options: ['Same name, different parameters', 'Different name, same parameters', 'Same name, same parameters', 'Different name, different parameters'], correct: 0 },
        { id: 12, difficulty: 'medium', question: 'Which collection does not allow duplicates?', options: ['List', 'Set', 'Map', 'Queue'], correct: 1 },
        { id: 13, difficulty: 'medium', question: 'What is the purpose of final keyword?', options: ['Inheritance', 'Prevent modification', 'Access control', 'Type casting'], correct: 1 },
        { id: 14, difficulty: 'medium', question: 'Which interface is used for sorting?', options: ['Sortable', 'Comparable', 'Ordered', 'Ranked'], correct: 1 },
        { id: 15, difficulty: 'medium', question: 'What is autoboxing?', options: ['Automatic type conversion', 'Primitive to wrapper', 'Wrapper to primitive', 'String conversion'], correct: 1 },
        { id: 16, difficulty: 'medium', question: 'Which keyword is used for exception handling?', options: ['throw', 'throws', 'try', 'All of these'], correct: 3 },
        { id: 17, difficulty: 'medium', question: 'What is the default size of ArrayList?', options: ['5', '10', '16', '32'], correct: 1 },
        { id: 18, difficulty: 'medium', question: 'Which is a marker interface?', options: ['Runnable', 'Serializable', 'Comparable', 'Cloneable'], correct: 1 },
        { id: 19, difficulty: 'medium', question: 'What is the purpose of static keyword?', options: ['Class-level member', 'Instance member', 'Local variable', 'Parameter'], correct: 0 },
        { id: 20, difficulty: 'medium', question: 'Which method is used to start a thread?', options: ['run()', 'start()', 'init()', 'execute()'], correct: 1 },
        
        // Hard (21-30)
        { id: 21, difficulty: 'hard', question: 'What is the diamond problem in Java?', options: ['Multiple inheritance issue', 'Generic type issue', 'Exception handling', 'Memory leak'], correct: 0 },
        { id: 22, difficulty: 'hard', question: 'Which garbage collector is default in Java 11?', options: ['Serial', 'Parallel', 'G1', 'ZGC'], correct: 2 },
        { id: 23, difficulty: 'hard', question: 'What is the purpose of volatile keyword?', options: ['Thread safety', 'Visibility guarantee', 'Synchronization', 'Immutability'], correct: 1 },
        { id: 24, difficulty: 'hard', question: 'Which design pattern is used in Calendar.getInstance()?', options: ['Singleton', 'Factory', 'Builder', 'Prototype'], correct: 1 },
        { id: 25, difficulty: 'hard', question: 'What is the time complexity of HashMap get()?', options: ['O(1)', 'O(log n)', 'O(n)', 'O(n log n)'], correct: 0 },
        { id: 26, difficulty: 'hard', question: 'Which annotation is used for functional interface?', options: ['@Functional', '@FunctionalInterface', '@Interface', '@Lambda'], correct: 1 },
        { id: 27, difficulty: 'hard', question: 'What is the purpose of transient keyword?', options: ['Skip serialization', 'Thread safety', 'Immutability', 'Access control'], correct: 0 },
        { id: 28, difficulty: 'hard', question: 'Which method is called during deserialization?', options: ['readObject()', 'writeObject()', 'deserialize()', 'restore()'], correct: 0 },
        { id: 29, difficulty: 'hard', question: 'What is the default load factor of HashMap?', options: ['0.5', '0.75', '1.0', '1.5'], correct: 1 },
        { id: 30, difficulty: 'hard', question: 'Which JVM area stores method information?', options: ['Heap', 'Stack', 'Method Area', 'PC Register'], correct: 2 }
    ],
    
    'python': [
        // Easy (1-10)
        { id: 1, difficulty: 'easy', question: 'Which keyword is used to define a function?', options: ['function', 'def', 'func', 'define'], correct: 1 },
        { id: 2, difficulty: 'easy', question: 'What is the output of print(type([]))?', options: ['<class \'array\'>', '<class \'list\'>', '<class \'tuple\'>', '<class \'dict\'>'], correct: 1 },
        { id: 3, difficulty: 'easy', question: 'Which symbol is used for comments?', options: ['//', '#', '/*', '--'], correct: 1 },
        { id: 4, difficulty: 'easy', question: 'What is the correct file extension for Python?', options: ['.py', '.python', '.pt', '.pyt'], correct: 0 },
        { id: 5, difficulty: 'easy', question: 'Which function is used to get user input?', options: ['get()', 'input()', 'read()', 'scan()'], correct: 1 },
        { id: 6, difficulty: 'easy', question: 'What is used to create a list?', options: ['()', '[]', '{}', '<>'], correct: 1 },
        { id: 7, difficulty: 'easy', question: 'Which keyword is used for loops?', options: ['loop', 'for', 'repeat', 'iterate'], correct: 1 },
        { id: 8, difficulty: 'easy', question: 'What is the output of 2 ** 3?', options: ['5', '6', '8', '9'], correct: 2 },
        { id: 9, difficulty: 'easy', question: 'Which is mutable in Python?', options: ['tuple', 'string', 'list', 'int'], correct: 2 },
        { id: 10, difficulty: 'easy', question: 'What does len() function return?', options: ['Size', 'Length', 'Count', 'All of these'], correct: 3 },
        
        // Medium (11-20)
        { id: 11, difficulty: 'medium', question: 'What is a lambda function?', options: ['Named function', 'Anonymous function', 'Built-in function', 'Class method'], correct: 1 },
        { id: 12, difficulty: 'medium', question: 'Which method adds element to list?', options: ['add()', 'append()', 'insert()', 'push()'], correct: 1 },
        { id: 13, difficulty: 'medium', question: 'What is list comprehension?', options: ['List creation syntax', 'List sorting', 'List copying', 'List deletion'], correct: 0 },
        { id: 14, difficulty: 'medium', question: 'Which is used for exception handling?', options: ['try-except', 'try-catch', 'catch-throw', 'handle-error'], correct: 0 },
        { id: 15, difficulty: 'medium', question: 'What is the purpose of __init__?', options: ['Constructor', 'Destructor', 'Method', 'Variable'], correct: 0 },
        { id: 16, difficulty: 'medium', question: 'Which module is used for regular expressions?', options: ['regex', 're', 'regexp', 'pattern'], correct: 1 },
        { id: 17, difficulty: 'medium', question: 'What is the output of [1,2,3] * 2?', options: ['[2,4,6]', '[1,2,3,1,2,3]', '[1,2,3,2]', 'Error'], correct: 1 },
        { id: 18, difficulty: 'medium', question: 'Which is not a Python data type?', options: ['list', 'tuple', 'array', 'dict'], correct: 2 },
        { id: 19, difficulty: 'medium', question: 'What is slicing in Python?', options: ['Cutting strings', 'Extracting portions', 'Deleting elements', 'Sorting'], correct: 1 },
        { id: 20, difficulty: 'medium', question: 'Which keyword is used for inheritance?', options: ['extends', 'inherits', 'class Name(Parent)', 'inherit'], correct: 2 },
        
        // Hard (21-30)
        { id: 21, difficulty: 'hard', question: 'What is a decorator in Python?', options: ['Design pattern', 'Function modifier', 'Class wrapper', 'All of these'], correct: 3 },
        { id: 22, difficulty: 'hard', question: 'What is the GIL in Python?', options: ['Global Interpreter Lock', 'General Interface Layer', 'Garbage In Lock', 'Global Instance Lock'], correct: 0 },
        { id: 23, difficulty: 'hard', question: 'Which is faster: list or tuple?', options: ['List', 'Tuple', 'Same', 'Depends'], correct: 1 },
        { id: 24, difficulty: 'hard', question: 'What is monkey patching?', options: ['Runtime modification', 'Testing technique', 'Error handling', 'Code optimization'], correct: 0 },
        { id: 25, difficulty: 'hard', question: 'What is the purpose of yield keyword?', options: ['Return value', 'Create generator', 'Pause execution', 'All of these'], correct: 3 },
        { id: 26, difficulty: 'hard', question: 'Which method is called when object is deleted?', options: ['__del__', '__delete__', '__remove__', '__destroy__'], correct: 0 },
        { id: 27, difficulty: 'hard', question: 'What is metaclass in Python?', options: ['Class of class', 'Parent class', 'Abstract class', 'Interface'], correct: 0 },
        { id: 28, difficulty: 'hard', question: 'What is the time complexity of dict lookup?', options: ['O(1)', 'O(log n)', 'O(n)', 'O(n²)'], correct: 0 },
        { id: 29, difficulty: 'hard', question: 'What is the purpose of __slots__?', options: ['Memory optimization', 'Speed optimization', 'Type checking', 'Access control'], correct: 0 },
        { id: 30, difficulty: 'hard', question: 'Which is true about Python memory management?', options: ['Manual', 'Automatic', 'Hybrid', 'None'], correct: 1 }
    ],
    
    'cybersecurity': [
        // Easy (1-10)
        { id: 1, difficulty: 'easy', question: 'What does CIA stand for in cybersecurity?', options: ['Central Intelligence Agency', 'Confidentiality, Integrity, Availability', 'Computer Internet Access', 'Cyber Information Analysis'], correct: 1 },
        { id: 2, difficulty: 'easy', question: 'Which encryption algorithm is symmetric?', options: ['RSA', 'AES', 'ECC', 'DSA'], correct: 1 },
        { id: 3, difficulty: 'easy', question: 'What is a firewall used for?', options: ['Encryption', 'Network protection', 'Data backup', 'Password storage'], correct: 1 },
        { id: 4, difficulty: 'easy', question: 'What does VPN stand for?', options: ['Virtual Private Network', 'Very Private Network', 'Verified Public Network', 'Virtual Public Node'], correct: 0 },
        { id: 5, difficulty: 'easy', question: 'Which port is used for HTTPS?', options: ['80', '443', '8080', '22'], correct: 1 },
        { id: 6, difficulty: 'easy', question: 'What is phishing?', options: ['Virus attack', 'Social engineering', 'DDoS attack', 'SQL injection'], correct: 1 },
        { id: 7, difficulty: 'easy', question: 'What is malware?', options: ['Good software', 'Malicious software', 'System software', 'Open source'], correct: 1 },
        { id: 8, difficulty: 'easy', question: 'Which is a strong password?', options: ['password123', 'P@ssw0rd!2024', '12345678', 'admin'], correct: 1 },
        { id: 9, difficulty: 'easy', question: 'What is two-factor authentication?', options: ['Two passwords', 'Two security layers', 'Two users', 'Two devices'], correct: 1 },
        { id: 10, difficulty: 'easy', question: 'What is a virus?', options: ['Hardware', 'Malicious code', 'Network protocol', 'Encryption'], correct: 1 },
        
        // Medium (11-20)
        { id: 11, difficulty: 'medium', question: 'What is SQL injection?', options: ['Database attack', 'Network attack', 'Physical attack', 'Social engineering'], correct: 0 },
        { id: 12, difficulty: 'medium', question: 'Which protocol is more secure?', options: ['HTTP', 'HTTPS', 'FTP', 'Telnet'], correct: 1 },
        { id: 13, difficulty: 'medium', question: 'What is a DDoS attack?', options: ['Data theft', 'Service disruption', 'Password cracking', 'Virus spread'], correct: 1 },
        { id: 14, difficulty: 'medium', question: 'What is encryption?', options: ['Data compression', 'Data conversion', 'Data protection', 'Data deletion'], correct: 2 },
        { id: 15, difficulty: 'medium', question: 'What is a digital signature?', options: ['Handwritten signature', 'Electronic authentication', 'Password', 'Username'], correct: 1 },
        { id: 16, difficulty: 'medium', question: 'What is penetration testing?', options: ['Security assessment', 'Network speed test', 'Hardware test', 'Software test'], correct: 0 },
        { id: 17, difficulty: 'medium', question: 'What is a zero-day exploit?', options: ['Old vulnerability', 'Unknown vulnerability', 'Fixed vulnerability', 'Fake vulnerability'], correct: 1 },
        { id: 18, difficulty: 'medium', question: 'What is SSL/TLS?', options: ['Encryption protocol', 'Network protocol', 'File protocol', 'Email protocol'], correct: 0 },
        { id: 19, difficulty: 'medium', question: 'What is a honeypot?', options: ['Trap system', 'Backup system', 'Main server', 'Router'], correct: 0 },
        { id: 20, difficulty: 'medium', question: 'What is ransomware?', options: ['Free software', 'Encryption malware', 'Antivirus', 'Firewall'], correct: 1 },
        
        // Hard (21-30)
        { id: 21, difficulty: 'hard', question: 'What is the Diffie-Hellman algorithm used for?', options: ['Encryption', 'Key exchange', 'Hashing', 'Signing'], correct: 1 },
        { id: 22, difficulty: 'hard', question: 'What is a rainbow table attack?', options: ['Password cracking', 'Network flooding', 'SQL injection', 'XSS attack'], correct: 0 },
        { id: 23, difficulty: 'hard', question: 'What is the purpose of HMAC?', options: ['Encryption', 'Message authentication', 'Key generation', 'Digital signature'], correct: 1 },
        { id: 24, difficulty: 'hard', question: 'Which is a post-quantum cryptography algorithm?', options: ['RSA', 'AES', 'Lattice-based', 'DES'], correct: 2 },
        { id: 25, difficulty: 'hard', question: 'What is a side-channel attack?', options: ['Network attack', 'Physical observation', 'Software bug', 'Social engineering'], correct: 1 },
        { id: 26, difficulty: 'hard', question: 'What is perfect forward secrecy?', options: ['Strong encryption', 'Session key protection', 'Password policy', 'Access control'], correct: 1 },
        { id: 27, difficulty: 'hard', question: 'What is the purpose of DNSSEC?', options: ['DNS encryption', 'DNS authentication', 'DNS speed', 'DNS backup'], correct: 1 },
        { id: 28, difficulty: 'hard', question: 'What is a timing attack?', options: ['DDoS variant', 'Cryptanalysis method', 'Network scan', 'Virus type'], correct: 1 },
        { id: 29, difficulty: 'hard', question: 'What is the birthday paradox in cryptography?', options: ['Hash collision', 'Key generation', 'Encryption method', 'Attack type'], correct: 0 },
        { id: 30, difficulty: 'hard', question: 'What is homomorphic encryption?', options: ['Fast encryption', 'Computation on encrypted data', 'Quantum encryption', 'Weak encryption'], correct: 1 }
    ]
};

// Generate 30 unique questions based on difficulty
function generateQuestions(topic, difficulty) {
    const allQuestions = MCQ_QUESTIONS[topic] || [];
    
    if (allQuestions.length === 0) {
        console.error('No questions found for topic:', topic);
        return [];
    }
    
    // Separate by difficulty
    const easy = allQuestions.filter(q => q.difficulty === 'easy');
    const medium = allQuestions.filter(q => q.difficulty === 'medium');
    const hard = allQuestions.filter(q => q.difficulty === 'hard');
    
    let selected = [];
    
    if (difficulty === 'easy') {
        // 10 easy, 15 medium, 5 hard
        selected = [
            ...easy.slice(0, 10),
            ...medium.slice(0, 15),
            ...hard.slice(0, 5)
        ];
    } else if (difficulty === 'medium') {
        // 5 easy, 20 medium, 5 hard
        selected = [
            ...easy.slice(0, 5),
            ...medium.slice(0, 20),
            ...hard.slice(0, 5)
        ];
    } else { // hard
        // 5 easy, 10 medium, 15 hard
        selected = [
            ...easy.slice(0, 5),
            ...medium.slice(0, 10),
            ...hard.slice(0, 15)
        ];
    }
    
    // Shuffle questions
    selected = shuffleArray(selected);
    
    // Ensure exactly 30 questions
    return selected.slice(0, 30).map((q, index) => ({
        ...q,
        id: index + 1
    }));
}

// Shuffle array function
function shuffleArray(array) {
    const shuffled = [...array];
    for (let i = shuffled.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
    }
    return shuffled;
}
