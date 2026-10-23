"""
fix_roles.py — Corrects all player roles to their real cricket positions.
Run: python fix_roles.py
"""
import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cricket_stats.db')

# (playerID, correct_role)
CORRECT_ROLES = [
    # ── PAKISTAN ──
    ('P71DE3F92', 'Batsman'),       # Babar Azam
    ('P0004342B', 'Bowler'),        # Shaheen Afridi
    ('P75AF86F9', 'WicketKeeper'),  # Mohammad Rizwan
    ('PBDF3B4D2', 'Batsman'),       # Fakhar Zaman
    ('PE3F948C0', 'Bowler'),        # Haris Rauf
    ('P29F5DABB', 'AllRounder'),    # Shadab Khan
    ('P1A432A1B', 'AllRounder'),    # Iftikhar Ahmed
    ('PF925B921', 'AllRounder'),    # Imad Wasim
    ('PEA437EF0', 'Bowler'),        # Naseem Shah
    ('P4A8A90AF', 'Bowler'),        # Hasan Ali
    ('P3F029C11', 'WicketKeeper'),  # Sarfaraz Ahmed
    ('PCFCA22C1', 'Batsman'),       # Imam-ul-Haq
    ('P0DD80991', 'AllRounder'),    # Mohammad Nawaz
    ('P25FBB2CD', 'Batsman'),       # Asif Ali
    ('P705ACC6C', 'AllRounder'),    # Shoaib Malik
    ('P16B123CE', 'Bowler'),        # Mohammad Amir
    ('P2E3880D5', 'AllRounder'),    # Haris Sohail
    ('P6723C724', 'Batsman'),       # Shan Masood
    ('PD8A1E857', 'AllRounder'),    # Aamer Jamal
    ('P1240A36B', 'AllRounder'),    # Salman Ali Agha
    ('PC8030CFF', 'Batsman'),       # Saud Shakeel
    ('P7D6E10ED', 'Bowler'),        # Usama Mir
    ('P0298793F', 'Bowler'),        # Zaman Khan
    ('P5A6AE32E', 'WicketKeeper'),  # Mohammad Haris
    ('P6B44EA3D', 'Batsman'),       # Saim Ayub

    # ── INDIA ──
    ('PD4141DCD', 'Batsman'),       # Virat Kohli
    ('P87A45F90', 'Batsman'),       # Rohit Sharma
    ('P6C580DBB', 'Bowler'),        # Jasprit Bumrah
    ('P7F5CE915', 'AllRounder'),    # Hardik Pandya
    ('PDEF91538', 'AllRounder'),    # Ravindra Jadeja
    ('P8599B033', 'WicketKeeper'),  # KL Rahul
    ('P2D8B97E5', 'Batsman'),       # Suryakumar Yadav
    ('PAAFFD043', 'WicketKeeper'),  # Rishabh Pant
    ('P5D1057E9', 'Bowler'),        # Mohammed Shami
    ('PCA332337', 'Bowler'),        # Mohammed Siraj
    ('P75E6CB06', 'Batsman'),       # Shubman Gill
    ('P56E2A987', 'Batsman'),       # Shreyas Iyer
    ('P988CB1E2', 'AllRounder'),    # Ravichandran Ashwin
    ('PCD7E72E4', 'WicketKeeper'),  # Ishan Kishan
    ('P09203B7A', 'Bowler'),        # Kuldeep Yadav
    ('PE0815A72', 'Bowler'),        # Yuzvendra Chahal
    ('PADAB3861', 'AllRounder'),    # Axar Patel
    ('P8ADDE65B', 'WicketKeeper'),  # Sanju Samson
    ('P0F78C9C0', 'AllRounder'),    # Washington Sundar
    ('P22139476', 'AllRounder'),    # Shardul Thakur
    ('PAC37679E', 'Bowler'),        # Arshdeep Singh
    ('P7DF09888', 'Bowler'),        # Umran Malik
    ('P2CFE662A', 'Batsman'),       # Ruturaj Gaikwad
    ('P9815F842', 'Bowler'),        # Deepak Chahar
    ('P565B42EB', 'Batsman'),       # Yashasvi Jaiswal

    # ── AUSTRALIA ──
    ('P08C7BB3A', 'Bowler'),        # Pat Cummins
    ('P491ECFD3', 'Batsman'),       # Steve Smith
    ('P0F73A11B', 'Batsman'),       # David Warner
    ('P0FD6CA11', 'Bowler'),        # Mitchell Starc
    ('P11052717', 'AllRounder'),    # Glenn Maxwell
    ('PD0FA150E', 'Batsman'),       # Marnus Labuschagne
    ('P3A77DE96', 'Bowler'),        # Josh Hazlewood
    ('P3CD6BE9B', 'Batsman'),       # Travis Head
    ('PCA2C0F47', 'Bowler'),        # Adam Zampa
    ('P47B05725', 'AllRounder'),    # Mitchell Marsh
    ('PC2706B9F', 'AllRounder'),    # Cameron Green
    ('PE6BA1C8C', 'WicketKeeper'),  # Alex Carey
    ('P4DDA1E11', 'AllRounder'),    # Marcus Stoinis
    ('PCBBE3519', 'WicketKeeper'),  # Josh Inglis
    ('P0202F062', 'Bowler'),        # Sean Abbott
    ('P1BB176C4', 'AllRounder'),    # Ashton Agar
    ('P1023CE06', 'Bowler'),        # Nathan Ellis
    ('PB93A888D', 'Bowler'),        # Spencer Johnson
    ('P136C7593', 'AllRounder'),    # Matthew Short
    ('P81F2AFF3', 'Batsman'),       # Tim David
    ('P3AEE83F4', 'AllRounder'),    # Aaron Hardie
    ('PC530D967', 'Bowler'),        # Riley Meredith
    ('P035735B1', 'Bowler'),        # Jason Behrendorff
    ('P118CB07B', 'Bowler'),        # Tanveer Sangha
    ('PC5FD76CC', 'Bowler'),        # Jhye Richardson

    # ── SOUTH AFRICA ──
    ('PAAF741DE', 'WicketKeeper'),  # Quinton de Kock
    ('P66D64519', 'Bowler'),        # Kagiso Rabada
    ('P187FBB22', 'Batsman'),       # David Miller
    ('P0D604124', 'Batsman'),       # Aiden Markram
    ('P164DB26C', 'WicketKeeper'),  # Heinrich Klaasen
    ('P19831011', 'Batsman'),       # Rassie van der Dussen
    ('PD85F6EDD', 'Bowler'),        # Anrich Nortje
    ('PE61FA0A5', 'Bowler'),        # Lungi Ngidi
    ('P6A1DD4A8', 'AllRounder'),    # Marco Jansen
    ('P68DD745D', 'Bowler'),        # Keshav Maharaj
    ('PD1A3815C', 'Bowler'),        # Tabraiz Shamsi
    ('P515C0561', 'Batsman'),       # Reeza Hendricks
    ('P30EDB765', 'Batsman'),       # Temba Bavuma
    ('P9AC780ED', 'Bowler'),        # Gerald Coetzee
    ('P3F37A3CD', 'AllRounder'),    # Wayne Parnell
    ('P97D466C8', 'Batsman'),       # Tristan Stubbs
    ('PB47FE5BA', 'AllRounder'),    # Andile Phehlukwayo
    ('PD935E980', 'Bowler'),        # Sisanda Magala
    ('P5EE668D1', 'Bowler'),        # Lizaad Williams
    ('PADA26900', 'Bowler'),        # Bjorn Fortuin
    ('PBD2399D2', 'AllRounder'),    # Donovan Ferreira
    ('P46A965CA', 'Bowler'),        # Nandre Burger
    ('P4BC5D209', 'WicketKeeper'),  # Ryan Rickelton
    ('P1F57BF9D', 'AllRounder'),    # Wiaan Mulder
    ('P53D45347', 'Batsman'),       # Dewald Brevis

    # ── NEW ZEALAND ──
    ('P0DB7DE3E', 'Batsman'),       # Kane Williamson
    ('P59C6C3F5', 'Bowler'),        # Trent Boult
    ('P4CD518FF', 'Bowler'),        # Tim Southee
    ('PEF62A856', 'WicketKeeper'),  # Devon Conway
    ('PD7976C93', 'AllRounder'),    # Daryl Mitchell
    ('P811800CD', 'WicketKeeper'),  # Glenn Phillips
    ('P03624212', 'AllRounder'),    # Mitchell Santner
    ('P2CA77C03', 'Bowler'),        # Lockie Ferguson
    ('PF2C07554', 'WicketKeeper'),  # Tom Latham
    ('P82DEDCFC', 'Bowler'),        # Matt Henry
    ('P9BC0336A', 'AllRounder'),    # Rachin Ravindra
    ('P3890A9E8', 'AllRounder'),    # James Neesham
    ('PACD390EB', 'Bowler'),        # Ish Sodhi
    ('P4B1E7424', 'Batsman'),       # Mark Chapman
    ('PDD775CC1', 'Batsman'),       # Finn Allen
    ('PA25229E8', 'Batsman'),       # Will Young
    ('P1E93C9E8', 'Bowler'),        # Adam Milne
    ('P0ADB342A', 'AllRounder'),    # Kyle Jamieson
    ('PDB9FA3AF', 'WicketKeeper'),  # Tim Seifert
    ('P691773BD', 'AllRounder'),    # Michael Bracewell
    ('PC9AB9663', 'Batsman'),       # Henry Nicholls
    ('P5EA5976E', 'Bowler'),        # Blair Tickner
    ('PDE1B895F', 'Bowler'),        # Ben Lister
    ('P6968DB94', 'Bowler'),        # Jacob Duffy
    ('PC39ACCE1', 'AllRounder'),    # Cole McConchie

    # ── ENGLAND ──
    ('P50632AA7', 'WicketKeeper'),  # Jos Buttler
    ('PF6187568', 'Batsman'),       # Joe Root
    ('P64BEB461', 'AllRounder'),    # Ben Stokes
    ('P310E25A6', 'WicketKeeper'),  # Jonny Bairstow
    ('P2E6251FF', 'Bowler'),        # Mark Wood
    ('PE0AFFDF1', 'Bowler'),        # Jofra Archer
    ('PA4959CCA', 'Bowler'),        # Adil Rashid
    ('P1C75D41F', 'AllRounder'),    # Moeen Ali
    ('P59ED0615', 'AllRounder'),    # Chris Woakes
    ('PB81E86B5', 'AllRounder'),    # Sam Curran
    ('P4A020195', 'Batsman'),       # Harry Brook
    ('P199340D7', 'Batsman'),       # Dawid Malan
    ('P947CC6B4', 'AllRounder'),    # Liam Livingstone
    ('P7B057B62', 'Bowler'),        # Reece Topley
    ('PFB7F37A4', 'AllRounder'),    # David Willey
    ('P9FC985E6', 'WicketKeeper'),  # Phil Salt
    ('P8A0D69B4', 'AllRounder'),    # Will Jacks
    ('P3B44FFAF', 'Bowler'),        # Gus Atkinson
    ('P7DD278E1', 'Batsman'),       # Ben Duckett
    ('P6F8B0765', 'Bowler'),        # Brydon Carse
    ('P5F12E0D3', 'Bowler'),        # Matthew Potts
    ('P8727B667', 'Bowler'),        # Rehan Ahmed
    ('P79FB8681', 'Bowler'),        # John Turner
    ('PDEC1ABA2', 'Bowler'),        # Luke Wood
    ('P67937F0A', 'Bowler'),        # Tom Hartley

    # ── WEST INDIES ──
    ('P30E045E6', 'WicketKeeper'),  # Nicholas Pooran
    ('PCE57815B', 'AllRounder'),    # Andre Russell
    ('PE06A327D', 'AllRounder'),    # Jason Holder
    ('P065AB4F9', 'WicketKeeper'),  # Shai Hope
    ('P8BA7E0AE', 'Batsman'),       # Rovman Powell
    ('PE23E7B52', 'Bowler'),        # Alzarri Joseph
    ('P0BC4CF81', 'AllRounder'),    # Kyle Mayers
    ('P9081A18D', 'Bowler'),        # Akeal Hosein
    ('P05FDF3C2', 'AllRounder'),    # Romario Shepherd
    ('P5B04C21B', 'Batsman'),       # Shimron Hetmyer
    ('P2884BB4F', 'Batsman'),       # Brandon King
    ('P35880B95', 'Batsman'),       # Johnson Charles
    ('PB56DFC65', 'Bowler'),        # Obed McCoy
    ('P2DD5A02C', 'Bowler'),        # Gudakesh Motie
    ('P3748B2F9', 'AllRounder'),    # Sherfane Rutherford
    ('PB165B1F3', 'Bowler'),        # Shamar Joseph
    ('PE77DED48', 'Bowler'),        # Oshane Thomas
    ('P4608228C', 'AllRounder'),    # Keemo Paul
    ('P0FFA97DB', 'AllRounder'),    # Roston Chase
    ('P9D337D8B', 'Batsman'),       # Shamarh Brooks
    ('P55EA08ED', 'Batsman'),       # Keacy Carty
    ('PF3B34C8E', 'Bowler'),        # Matthew Forde
    ('P4F4BAD03', 'AllRounder'),    # Justin Greaves
    ('P05FFAC0D', 'Batsman'),       # Alick Athanaze
    ('PAC9E3F19', 'Bowler'),        # Yannic Cariah

    # ── SRI LANKA ──
    ('P5613566B', 'AllRounder'),    # Wanindu Hasaranga
    ('PE674EFFD', 'Batsman'),       # Pathum Nissanka
    ('P2A4D430F', 'WicketKeeper'),  # Kusal Mendis
    ('PA11E0136', 'Bowler'),        # Maheesh Theekshana
    ('P901143F5', 'Bowler'),        # Dushmantha Chameera
    ('P8C206E24', 'Batsman'),       # Charith Asalanka
    ('P27ABAA99', 'AllRounder'),    # Dasun Shanaka
    ('PDEEB4D80', 'Bowler'),        # Matheesha Pathirana
    ('PC39F9C48', 'Bowler'),        # Dilshan Madushanka
    ('P64C9DC9C', 'AllRounder'),    # Dhananjaya de Silva
    ('PCBF1DCEC', 'WicketKeeper'),  # Sadeera Samarawickrama
    ('PD04B705C', 'AllRounder'),    # Dunith Wellalage
    ('P11776FCB', 'Bowler'),        # Kasun Rajitha
    ('PDEAB1E38', 'Bowler'),        # Lahiru Kumara
    ('PA86291A9', 'Bowler'),        # Pramod Madushan
    ('P3A30995F', 'Batsman'),       # Bhanuka Rajapaksa
    ('P178C7E4F', 'AllRounder'),    # Angelo Mathews
    ('P639D322A', 'Bowler'),        # Nuwan Thushara
    ('PF891122E', 'AllRounder'),    # Chamika Karunaratne
    ('P82D55CF4', 'WicketKeeper'),  # Kusal Perera
    ('PA476B911', 'Bowler'),        # Akila Dananjaya
    ('P5508AC2C', 'Bowler'),        # Binura Fernando
    ('PE7A54126', 'AllRounder'),    # Kamindu Mendis
    ('P9C8CE466', 'Batsman'),       # Ashen Bandara
    ('P84E96D00', 'Bowler'),        # Dushan Hemantha

    # ── BANGLADESH ──
    ('P78A1B768', 'AllRounder'),    # Shakib Al Hasan
    ('P97809AC4', 'Bowler'),        # Mustafizur Rahman
    ('PA7702AD1', 'WicketKeeper'),  # Mushfiqur Rahim
    ('P795194FE', 'AllRounder'),    # Mahmudullah
    ('PB42E2DB6', 'WicketKeeper'),  # Litton Das
    ('PE5BCE815', 'Bowler'),        # Taskin Ahmed
    ('P562180F5', 'Batsman'),       # Najmul Hossain Shanto
    ('P9ED124E5', 'AllRounder'),    # Mehidy Hasan Miraz
    ('PD242D6A1', 'Bowler'),        # Shoriful Islam
    ('P792A7E14', 'Batsman'),       # Towhid Hridoy
    ('PF08CAC2B', 'Bowler'),        # Hasan Mahmud
    ('P996ED363', 'AllRounder'),    # Afif Hossain
    ('PE60BC984', 'AllRounder'),    # Soumya Sarkar
    ('P9FA47595', 'Batsman'),       # Tanzid Hasan
    ('PD9442559', 'Bowler'),        # Nasum Ahmed
    ('P403F48D7', 'AllRounder'),    # Mahedi Hasan
    ('P56AE3E90', 'Bowler'),        # Rishad Hossain
    ('P3F6E79AA', 'Bowler'),        # Tanzim Hasan Sakib
    ('PBE9A857C', 'Bowler'),        # Taijul Islam
    ('P5FA58F7C', 'WicketKeeper'),  # Nurul Hasan
    ('P6FC79AB2', 'AllRounder'),    # Shamim Hossain
    ('PE76C3847', 'Bowler'),        # Ebadot Hossain
    ('P0B5AC020', 'Bowler'),        # Mrittunjoy Chowdhury
    ('PA9B8D5F3', 'Batsman'),       # Rony Talukdar
    ('PFA1272C5', 'Batsman'),       # Parvez Hossain Emon

    # ── AFGHANISTAN ──
    ('P8BA99CF7', 'Bowler'),        # Rashid Khan
    ('PCF332E2F', 'WicketKeeper'),  # Rahmanullah Gurbaz
    ('PD8E14B03', 'AllRounder'),    # Mohammad Nabi
    ('P22992078', 'Bowler'),        # Mujeeb Ur Rahman
    ('P23F4B8D4', 'Bowler'),        # Fazalhaq Farooqi
    ('P01325277', 'Batsman'),       # Ibrahim Zadran
    ('P25DAD156', 'Bowler'),        # Naveen-ul-Haq
    ('P4BD1B84D', 'Batsman'),       # Hashmatullah Shahidi
    ('PB8363D81', 'Batsman'),       # Najibullah Zadran
    ('PC889E109', 'AllRounder'),    # Azmatullah Omarzai
    ('PA86D569F', 'Bowler'),        # Noor Ahmad
    ('PBDED3AD9', 'AllRounder'),    # Gulbadin Naib
    ('PEB18600D', 'Batsman'),       # Rahmat Shah
    ('PE17315D9', 'Bowler'),        # Fareed Ahmad
    ('P675D972B', 'AllRounder'),    # Karim Janat
    ('P7DC1B1F5', 'Batsman'),       # Hazratullah Zazai
    ('PBFAA8B5C', 'Bowler'),        # Qais Ahmad
    ('P347FC29C', 'Bowler'),        # Mohammad Saleem
    ('PF87BA6EF', 'Bowler'),        # Wafadar Momand
    ('PEDCEC68A', 'WicketKeeper'),  # Ikram Alikhil
    ('PB322CB89', 'AllRounder'),    # Riaz Hassan
    ('PD3FCE940', 'AllRounder'),    # Sharafuddin Ashraf
    ('PCFDF5290', 'Batsman'),       # Darwish Rasooli
    ('P6C65B541', 'Batsman'),       # Sediqullah Atal
    ('PBAF4BB4C', 'Bowler'),        # Zahir Khan
]

conn = sqlite3.connect(DB_PATH)
updated = 0
for pid, role in CORRECT_ROLES:
    cur = conn.execute("UPDATE Players SET playerRole=? WHERE playerID=?", (role, pid))
    updated += cur.rowcount
conn.commit()
conn.close()
print(f"Fixed roles for {updated} players.")
