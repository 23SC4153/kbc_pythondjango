from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Times New Roman"
style.font.size = Pt(12)

title = doc.add_heading("OS 101 - Final Activity 2", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = sub.add_run("Operating System Management and Computer Networking")
run.bold = True
run.font.size = Pt(13)

doc.add_paragraph("")

content = [
    ("1. Explain the concept of Operating System Management. Discuss why it is important in maintaining the performance, security, and reliability of a computer system.",
     [
         "Operating System Management basically means the OS is the one taking care of everything inside the computer so the user dont have to worry about it. The operating system is the software that sits between the hardware and the applications we use everyday. When you open a program or plug in a USB, the OS is the one talking to the hardware for you.",
         "The OS manages a lot of resources. It handles process management, wich means deciding wich program runs first and how much CPU time each one gets. It also does memory management, so every application gets a fair share of the RAM and doesnt mess with the memory of other programs. Storage management is also part of it, the OS keeps files organized in the hard drive or SSD. Device management and file management are also included, plus networking when the computer connects to the internet.",
         "This is important for performance because the OS makes sure the CPU and memory are used efficiently. Without a good scheduler, one program could hog all the CPU and the whole system would become slow. For security, the OS controls who can access what files, it handles user accounts, passwords, and permissions. It also has firewalls and updates that protects the computer from viruses and hackers. And for reliability, the OS has error handling and recovery tools so that if a program crashes, it doesnt take down the entire system. It also manages backups and logs, wich helps in fixing problems later.",
         "So in short, without OS management the hardware would just be a box that does nothing, and the computer would be unstable, unsafe, and slow.",
     ]),
    ("2. A computer frequently freezes because of high CPU and memory utilization. As an IT professional, what steps would you take to identify and resolve the problem using operating system monitoring tools?",
     [
         "First thing I would do is confirm the problem. I would open the Task Manager in Windows (or Activity Monitor in Mac, or top/htop in Linux) and check the CPU and memory usage. If the CPU is stuck at 90 to 100 percent or the RAM is almost full, then that is realy the cause of the freezing.",
         "Next, I would look at wich process is eating all the resources. In Task Manager I would sort by CPU and by Memory so I can see the top offenders. Sometimes its a normal program like a browser with too many tabs, but sometimes its a virus or a process thats stuck in a loop. I would also check the number of processes and the uptime, because a computer that has been running for weeks without restart often behaves like this.",
         "After that I would use Resource Monitor for a deeper look. It shows real time graphs for CPU, memory, disk, and network. If the disk usage is at 100 percent even though CPU is fine, then the problem might be a failing hard drive or too many startup programs. I would also check the Event Viewer for errors, because system logs can tell you wich service crashed or kept failing.",
         "Once I know the culprit, I can resolve it. If its a normal app using too much, I would end the task or restart it. If its too many startup programs, I would disable the unecessary ones in the Startup tab. If its malware, I would run a full antivirus scan. If its a driver problem, I would update or roll back the driver. And if the RAM is really not enough for the work being done, then adding more memory is the permanent fix.",
         "Finally I would restart the computer, update the OS and drivers, and then monitor it again for a few days to make sure the problem doesnt come back. Documenting everything is also important so that if it happens again we already know the solution.",
     ]),
    ("3. Explain what computer networking is and discuss its importance in modern computing. Provide practical examples of how networking supports schools, businesses, and other organizations.",
     [
         "Computer networking is the practice of connecting two or more computers together so they can share data, resources, and services. When computers are networked, they can talk to each other using wired connections like Ethernet or wireless connections like Wi-Fi. The rules that govern this communication are called protocols, and the most common one is TCP/IP which is the basis of the internet.",
         "There are different types of networks. A PAN is personal, like connecting your phone to your bluetooth earphones. A LAN is local, like the network inside a house, school, or office. A WAN covers a wide area and the biggest WAN in the world is the internet itself.",
         "Networking is very important in modern computing because nobody uses a computer alone anymore. It allows sharing of hardware and files, it allows people to communicate through email and video calls, and it gives access to cloud services and online information.",
         "In schools, networking lets students and teachers share modules and files through a school portal or Google Classroom. It also lets a computer laboratory share one printer and one internet connection instead of buying one for each computer. During online classes, networking is what makes video conferencing posible.",
         "In businesses, networking is used for email, for keeping records in a shared database, and for letting employees work from home through a VPN. Retail stores use networks for their point of sale systems and for processing credit card payments. Big companies also use networks to connect their branches in different cities.",
         "For other organizations, hospitals use networks so that patient records can be accessed by authorized doctors quickly, and government offices use networks to deliver services online to citizens. Even small things like a public Wi-Fi hotspot in a cafe is a network that supports both the business and its customers.",
     ]),
    ("4. Differentiate TCP and UDP in terms of reliability, speed, and data transmission. Explain why certain applications use TCP while others use UDP.",
     [
         "TCP stands for Transmission Control Protocol and UDP stands for User Datagram Protocol. Both are transport layer protocols, but they work in very different ways.",
         "In terms of reliability, TCP is reliable because it uses a three way handshake to establish a connection before sending data, and it checks that every packet arrived correctly. If a packet is lost, TCP will resend it. UDP on the other hand is not reliable at all. It just sends the data and doesnt care if it arrives or not. There is no handshake and no retransmission.",
         "Because of that, UDP is faster than TCP. TCP has more overhead because of the connection setup, acknowledgements, and error checking. UDP has a smaller header and does less work, so it can send data quickly. Speed wise UDP wins, reliability wise TCP wins.",
         "For data transmission, TCP is a stream based protocol. It makes sure the data arrives in the correct order, so if packets come out of order it rearranges them. UDP is message based, it just sends datagrams and each one is independent. Out of order or duplicate packets are just dropped or passed along.",
         "Now, certain applications use TCP because they need every single byte to be correct. Websites and email use TCP because you cant have missing words in a message or missing parts of a webpage. File transfers, online banking, and SSH also use TCP because accuracy matters more than speed.",
         "Other applications use UDP because they need speed and can afford to lose a little data. Live video streaming and video calls use UDP because a delayed frame is worse than a missing one, you would rather the video continue than wait for a lost frame. Online games and DNS lookups also use UDP because a fast response is what matters, if one small update is lost the next one will just replace it.",
         "So basically, use TCP when correctness matters, and use UDP when speed matters.",
     ]),
]

for question, paragraphs in content:
    h = doc.add_heading(question, level=1)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0, 0, 0)
    for p in paragraphs:
        para = doc.add_paragraph(p)
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        para.paragraph_format.space_after = Pt(10)
    doc.add_paragraph("")

out = r"C:\Users\User\Desktop\kbc_pythondjango\OS 101 - Final Activity 2.docx"
doc.save(out)
print("saved:", out)
