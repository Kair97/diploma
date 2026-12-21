"""Bibliographic database of the thesis.

Every entry was checked against a publisher page, Crossref/OpenAlex record, arXiv page or RFC Editor page
while the literature review was compiled (see literature/ for the verification notes). Fields:
  kind: article | inproceedings | book | incollection | techreport | misc
"""

REFS = {
    # ------------------------------------------------------------ classical algorithms
    "dijkstra1959": dict(kind="article", authors=["E. W. Dijkstra"], title="A note on two problems in connexion with graphs",
                         venue="Numerische Mathematik", volume="1", pages="269-271", year=1959, doi="10.1007/BF01386390"),
    "bellman1958": dict(kind="article", authors=["R. Bellman"], title="On a routing problem", venue="Quarterly of Applied Mathematics",
                        volume="16", number="1", pages="87-90", year=1958, doi="10.1090/qam/102435"),
    "ford1956": dict(kind="techreport", authors=["L. R. Ford Jr."], title="Network flow theory", venue="RAND Corporation, Santa Monica, CA, Paper P-923",
                     year=1956),
    "moore1959": dict(kind="inproceedings", authors=["E. F. Moore"], title="The shortest path through a maze",
                      venue="Proceedings of an International Symposium on the Theory of Switching, Part II", publisher="Harvard University Press",
                      pages="285-292", year=1959),
    "floyd1962": dict(kind="article", authors=["R. W. Floyd"], title="Algorithm 97: Shortest path", venue="Communications of the ACM", volume="5",
                      number="6", pages="345", year=1962, doi="10.1145/367766.368168"),
    "johnson1977": dict(kind="article", authors=["D. B. Johnson"], title="Efficient algorithms for shortest paths in sparse networks",
                        venue="Journal of the ACM", volume="24", number="1", pages="1-13", year=1977, doi="10.1145/321992.321993"),
    "hart1968": dict(kind="article", authors=["P. E. Hart", "N. J. Nilsson", "B. Raphael"],
                     title="A formal basis for the heuristic determination of minimum cost paths",
                     venue="IEEE Transactions on Systems Science and Cybernetics", volume="4", number="2", pages="100-107", year=1968,
                     doi="10.1109/TSSC.1968.300136"),
    "nicholson1966": dict(kind="article", authors=["T. A. J. Nicholson"], title="Finding the shortest route between two points in a network",
                          venue="The Computer Journal", volume="9", number="3", pages="275-280", year=1966, doi="10.1093/comjnl/9.3.275"),
    "pape1974": dict(kind="article", authors=["U. Pape"], title="Implementation and efficiency of Moore-algorithms for the shortest route problem",
                     venue="Mathematical Programming", volume="7", pages="212-222", year=1974, doi="10.1007/BF01585517"),
    "bertsekas1993": dict(kind="article", authors=["D. P. Bertsekas"], title="A simple and fast label correcting algorithm for shortest paths",
                          venue="Networks", volume="23", number="8", pages="703-709", year=1993, doi="10.1002/net.3230230808"),
    "dial1969": dict(kind="article", authors=["R. B. Dial"], title="Algorithm 360: Shortest-path forest with topological ordering",
                     venue="Communications of the ACM", volume="12", number="11", pages="632-633", year=1969, doi="10.1145/363269.363610"),
    "schrijver2012": dict(kind="article", authors=["A. Schrijver"], title="On the history of the shortest path problem",
                          venue="Documenta Mathematica", volume="Extra Volume: Optimization Stories", pages="155-167", year=2012,
                          doi="10.4171/DMS/6/19"),
    # ------------------------------------------------------------ priority queues, experimental studies
    "williams1964": dict(kind="article", authors=["J. W. J. Williams"], title="Algorithm 232: Heapsort", venue="Communications of the ACM",
                         volume="7", number="6", pages="347-348", year=1964, doi="10.1145/512274.3734138"),
    "johnson1975": dict(kind="article", authors=["D. B. Johnson"], title="Priority queues with update and finding minimum spanning trees",
                        venue="Information Processing Letters", volume="4", number="3", pages="53-57", year=1975,
                        doi="10.1016/0020-0190(75)90001-0"),
    "fredman1987": dict(kind="article", authors=["M. L. Fredman", "R. E. Tarjan"],
                        title="Fibonacci heaps and their uses in improved network optimization algorithms", venue="Journal of the ACM",
                        volume="34", number="3", pages="596-615", year=1987, doi="10.1145/28869.28874"),
    "fredman1986": dict(kind="article", authors=["M. L. Fredman", "R. Sedgewick", "D. D. Sleator", "R. E. Tarjan"],
                        title="The pairing heap: A new form of self-adjusting heap", venue="Algorithmica", volume="1", pages="111-129",
                        year=1986, doi="10.1007/BF01840439"),
    "ahuja1990": dict(kind="article", authors=["R. K. Ahuja", "K. Mehlhorn", "J. B. Orlin", "R. E. Tarjan"],
                      title="Faster algorithms for the shortest path problem", venue="Journal of the ACM", volume="37", number="2",
                      pages="213-223", year=1990, doi="10.1145/77600.77615"),
    "thorup1999": dict(kind="article", authors=["M. Thorup"],
                       title="Undirected single-source shortest paths with positive integer weights in linear time", venue="Journal of the ACM",
                       volume="46", number="3", pages="362-394", year=1999, doi="10.1145/316542.316548"),
    "thorup2004": dict(kind="article", authors=["M. Thorup"],
                       title="Integer priority queues with decrease key in constant time and the single source shortest paths problem",
                       venue="Journal of Computer and System Sciences", volume="69", number="3", pages="330-353", year=2004,
                       doi="10.1016/j.jcss.2004.04.003"),
    "cherkassky1996": dict(kind="article", authors=["B. V. Cherkassky", "A. V. Goldberg", "T. Radzik"],
                           title="Shortest paths algorithms: Theory and experimental evaluation", venue="Mathematical Programming",
                           volume="73", pages="129-174", year=1996, doi="10.1007/BF02592101"),
    "zhan1998": dict(kind="article", authors=["F. B. Zhan", "C. E. Noon"], title="Shortest path algorithms: An evaluation using real road networks",
                     venue="Transportation Science", volume="32", number="1", pages="65-73", year=1998, doi="10.1287/trsc.32.1.65"),
    "larkin2014": dict(kind="inproceedings", authors=["D. H. Larkin", "S. Sen", "R. E. Tarjan"],
                       title="A back-to-basics empirical study of priority queues",
                       venue="Proceedings of the 16th Workshop on Algorithm Engineering and Experiments (ALENEX)", publisher="SIAM",
                       pages="61-72", year=2014, doi="10.1137/1.9781611973198.7"),
    # ------------------------------------------------------------ recent theory
    "duan2025": dict(kind="inproceedings", authors=["R. Duan", "J. Mao", "X. Mao", "X. Shu", "L. Yin"],
                     title="Breaking the sorting barrier for directed single-source shortest paths",
                     venue="Proceedings of the 57th Annual ACM Symposium on Theory of Computing (STOC)", pages="36-44", year=2025,
                     doi="10.1145/3717823.3718179"),
    "duan2026": dict(kind="inproceedings", authors=["R. Duan", "X. Mao", "X. Shu", "L. Yin"],
                     title="A faster directed single-source shortest path algorithm",
                     venue="53rd International Colloquium on Automata, Languages, and Programming (ICALP), LIPIcs vol. 374",
                     pages="81:1-81:23", year=2026, doi="10.4230/LIPIcs.ICALP.2026.81"),
    "duan2023": dict(kind="inproceedings", authors=["R. Duan", "J. Mao", "X. Shu", "L. Yin"],
                     title="A randomized algorithm for single-source shortest path on undirected real-weighted graphs",
                     venue="IEEE 64th Annual Symposium on Foundations of Computer Science (FOCS)", pages="484-492", year=2023,
                     doi="10.1109/FOCS57990.2023.00035"),
    "haeupler2024": dict(kind="inproceedings", authors=["B. Haeupler", "R. Hladík", "V. Rozhoň", "R. E. Tarjan", "J. Tětek"],
                         title="Universal optimality of Dijkstra via beyond-worst-case heaps",
                         venue="IEEE 65th Annual Symposium on Foundations of Computer Science (FOCS)", pages="2099-2130", year=2024,
                         doi="10.1109/FOCS61266.2024.00125"),
    "bernstein2025": dict(kind="article", authors=["A. Bernstein", "D. Nanongkai", "C. Wulff-Nilsen"],
                          title="Negative-weight single-source shortest paths in near-linear time", venue="Journal of the ACM", volume="72",
                          number="4", pages="1-34", year=2025, doi="10.1145/3742890"),
    "fineman2024": dict(kind="inproceedings", authors=["J. T. Fineman"],
                        title="Single-source shortest paths with negative real weights in Õ(mn^(8/9)) time",
                        venue="Proceedings of the 56th Annual ACM Symposium on Theory of Computing (STOC)", pages="3-14", year=2024,
                        doi="10.1145/3618260.3649614"),
    "castro2025": dict(kind="misc", authors=["L. Castro", "T. Clementino", "R. de Freitas"],
                       title="Implementation and brief experimental analysis of the Duan et al. (2025) algorithm for single-source shortest paths",
                       venue="arXiv preprint arXiv:2511.03007", year=2025, url="https://arxiv.org/abs/2511.03007"),
    "valko2025": dict(kind="misc", authors=["D. Valko", "R. Paranjpe", "J. Marx Gómez"],
                      title="An empirical evaluation of BMSSP and Dijkstra's algorithm for the Lightning Network",
                      venue="arXiv preprint arXiv:2509.13448", year=2025, url="https://arxiv.org/abs/2509.13448"),
    "meyer2003": dict(kind="article", authors=["U. Meyer", "P. Sanders"], title="Δ-stepping: A parallelizable shortest path algorithm",
                      venue="Journal of Algorithms", volume="49", number="1", pages="114-152", year=2003,
                      doi="10.1016/S0196-6774(03)00076-2"),
    "dong2021": dict(kind="inproceedings", authors=["X. Dong", "Y. Gu", "Y. Sun", "Y. Zhang"],
                     title="Efficient stepping algorithms and implementations for parallel shortest paths",
                     venue="Proceedings of the 33rd ACM Symposium on Parallelism in Algorithms and Architectures (SPAA)", pages="184-197",
                     year=2021, doi="10.1145/3409964.3461782"),
    # ------------------------------------------------------------ books
    "clrs2022": dict(kind="book", authors=["T. H. Cormen", "C. E. Leiserson", "R. L. Rivest", "C. Stein"], title="Introduction to Algorithms",
                     edition="4th ed.", publisher="MIT Press", address="Cambridge, MA", year=2022),
    "ahuja1993": dict(kind="book", authors=["R. K. Ahuja", "T. L. Magnanti", "J. B. Orlin"],
                      title="Network Flows: Theory, Algorithms, and Applications", publisher="Prentice Hall", address="Englewood Cliffs, NJ",
                      year=1993),
    "mehlhorn2008": dict(kind="book", authors=["K. Mehlhorn", "P. Sanders"], title="Algorithms and Data Structures: The Basic Toolbox",
                         publisher="Springer", address="Berlin", year=2008, doi="10.1007/978-3-540-77978-0"),
    "kurose2021": dict(kind="book", authors=["J. F. Kurose", "K. W. Ross"], title="Computer Networking: A Top-Down Approach", edition="8th ed.",
                       publisher="Pearson", address="Hoboken, NJ", year=2021),
    "medhi2017": dict(kind="book", authors=["D. Medhi", "K. Ramasamy"], title="Network Routing: Algorithms, Protocols, and Architectures",
                      edition="2nd ed.", publisher="Morgan Kaufmann", address="Cambridge, MA", year=2017),
    "bertsekas1992": dict(kind="book", authors=["D. P. Bertsekas", "R. G. Gallager"], title="Data Networks", edition="2nd ed.",
                          publisher="Prentice Hall", address="Englewood Cliffs, NJ", year=1992),
    "newman2018": dict(kind="book", authors=["M. Newman"], title="Networks", edition="2nd ed.", publisher="Oxford University Press",
                       address="Oxford", year=2018),
    "penrose2003": dict(kind="book", authors=["M. Penrose"], title="Random Geometric Graphs", publisher="Oxford University Press",
                        address="Oxford", year=2003),
    "mcgeoch2012": dict(kind="book", authors=["C. C. McGeoch"], title="A Guide to Experimental Algorithmics",
                        publisher="Cambridge University Press", address="Cambridge", year=2012, doi="10.1017/CBO9780511843747"),
    # ------------------------------------------------------------ speed-up techniques
    "bast2016": dict(kind="incollection", authors=["H. Bast", "D. Delling", "A. Goldberg", "M. Müller-Hannemann", "T. Pajor", "P. Sanders",
                                                   "D. Wagner", "R. F. Werneck"],
                     title="Route planning in transportation networks", venue="Algorithm Engineering: Selected Results and Surveys, LNCS 9220",
                     publisher="Springer", pages="19-80", year=2016, doi="10.1007/978-3-319-49487-6_2"),
    "sommer2014": dict(kind="article", authors=["C. Sommer"], title="Shortest-path queries in static networks", venue="ACM Computing Surveys",
                       volume="46", number="4", pages="1-31", year=2014, doi="10.1145/2530531"),
    "wu2012": dict(kind="article", authors=["L. Wu", "X. Xiao", "D. Deng", "G. Cong", "A. D. Zhu", "S. Zhou"],
                   title="Shortest path and distance queries on road networks: An experimental evaluation",
                   venue="Proceedings of the VLDB Endowment", volume="5", number="5", pages="406-417", year=2012,
                   doi="10.14778/2140436.2140438"),
    "goldberg2005": dict(kind="inproceedings", authors=["A. V. Goldberg", "C. Harrelson"],
                         title="Computing the shortest path: A* search meets graph theory",
                         venue="Proceedings of the 16th Annual ACM-SIAM Symposium on Discrete Algorithms (SODA)", publisher="SIAM",
                         pages="156-165", year=2005),
    "gutman2004": dict(kind="inproceedings", authors=["R. J. Gutman"],
                       title="Reach-based routing: A new approach to shortest path algorithms optimized for road networks",
                       venue="Proceedings of the 6th Workshop on Algorithm Engineering and Experiments (ALENEX)", publisher="SIAM",
                       pages="100-111", year=2004),
    "sanders2005": dict(kind="inproceedings", authors=["P. Sanders", "D. Schultes"], title="Highway hierarchies hasten exact shortest path queries",
                        venue="Algorithms - ESA 2005, LNCS 3669", publisher="Springer", pages="568-579", year=2005, doi="10.1007/11561071_51"),
    "geisberger2008": dict(kind="inproceedings", authors=["R. Geisberger", "P. Sanders", "D. Schultes", "D. Delling"],
                           title="Contraction hierarchies: Faster and simpler hierarchical routing in road networks",
                           venue="Experimental Algorithms (WEA 2008), LNCS 5038", publisher="Springer", pages="319-333", year=2008,
                           doi="10.1007/978-3-540-68552-4_24"),
    "geisberger2012": dict(kind="article", authors=["R. Geisberger", "P. Sanders", "D. Schultes", "C. Vetter"],
                           title="Exact routing in large road networks using contraction hierarchies", venue="Transportation Science",
                           volume="46", number="3", pages="388-404", year=2012, doi="10.1287/trsc.1110.0401"),
    "bast2007": dict(kind="article", authors=["H. Bast", "S. Funke", "P. Sanders", "D. Schultes"],
                     title="Fast routing in road networks with transit nodes", venue="Science", volume="316", number="5824", pages="566",
                     year=2007, doi="10.1126/science.1137521"),
    "delling2017": dict(kind="article", authors=["D. Delling", "A. V. Goldberg", "T. Pajor", "R. F. Werneck"],
                        title="Customizable route planning in road networks", venue="Transportation Science", volume="51", number="2",
                        pages="566-591", year=2017, doi="10.1287/trsc.2014.0579"),
    "dibbelt2016": dict(kind="article", authors=["J. Dibbelt", "B. Strasser", "D. Wagner"], title="Customizable contraction hierarchies",
                        venue="ACM Journal of Experimental Algorithmics", volume="21", number="1", pages="1.5:1-1.5:49", year=2016,
                        doi="10.1145/2886843"),
    "abraham2011": dict(kind="inproceedings", authors=["I. Abraham", "D. Delling", "A. V. Goldberg", "R. F. Werneck"],
                        title="A hub-based labeling algorithm for shortest paths in road networks",
                        venue="Experimental Algorithms (SEA 2011), LNCS 6630", publisher="Springer", pages="230-241", year=2011,
                        doi="10.1007/978-3-642-20662-7_20"),
    "abraham2016": dict(kind="article", authors=["I. Abraham", "D. Delling", "A. Fiat", "A. V. Goldberg", "R. F. Werneck"],
                        title="Highway dimension and provably efficient shortest path algorithms", venue="Journal of the ACM", volume="63",
                        number="5", pages="1-26", year=2016, doi="10.1145/2985473"),
    "akiba2013": dict(kind="inproceedings", authors=["T. Akiba", "Y. Iwata", "Y. Yoshida"],
                      title="Fast exact shortest-path distance queries on large networks by pruned landmark labeling",
                      venue="Proceedings of the 2013 ACM SIGMOD International Conference on Management of Data", pages="349-360", year=2013,
                      doi="10.1145/2463676.2465315"),
    # ------------------------------------------------------------ dynamic shortest paths
    "ramalingam1996": dict(kind="article", authors=["G. Ramalingam", "T. Reps"],
                           title="An incremental algorithm for a generalization of the shortest-path problem", venue="Journal of Algorithms",
                           volume="21", number="2", pages="267-305", year=1996, doi="10.1006/jagm.1996.0046"),
    "frigioni2000": dict(kind="article", authors=["D. Frigioni", "A. Marchetti-Spaccamela", "U. Nanni"],
                         title="Fully dynamic algorithms for maintaining shortest paths trees", venue="Journal of Algorithms", volume="34",
                         number="2", pages="251-281", year=2000, doi="10.1006/jagm.1999.1048"),
    "narvaez2000": dict(kind="article", authors=["P. Narváez", "K.-Y. Siu", "H.-Y. Tzeng"],
                        title="New dynamic algorithms for shortest path tree computation", venue="IEEE/ACM Transactions on Networking",
                        volume="8", number="6", pages="734-746", year=2000, doi="10.1109/90.893870"),
    "narvaez2001": dict(kind="article", authors=["P. Narváez", "K.-Y. Siu", "H.-Y. Tzeng"],
                        title="New dynamic SPT algorithm based on a ball-and-string model", venue="IEEE/ACM Transactions on Networking",
                        volume="9", number="6", pages="706-718", year=2001, doi="10.1109/90.974525"),
    "demetrescu2004": dict(kind="article", authors=["C. Demetrescu", "G. F. Italiano"], title="A new approach to dynamic all pairs shortest paths",
                           venue="Journal of the ACM", volume="51", number="6", pages="968-992", year=2004, doi="10.1145/1039488.1039492"),
    "ferone2017": dict(kind="article", authors=["D. Ferone", "P. Festa", "A. Napoletano", "T. Pastore"],
                       title="Shortest paths on dynamic graphs: A survey", venue="Pesquisa Operacional", volume="37", number="3",
                       pages="487-508", year=2017, doi="10.1590/0101-7438.2017.037.03.0487"),
    # ------------------------------------------------------------ network systems
    "moy1998": dict(kind="techreport", authors=["J. Moy"], title="OSPF version 2", venue="RFC 2328, Internet Engineering Task Force", year=1998,
                    doi="10.17487/RFC2328"),
    "callon1990": dict(kind="techreport", authors=["R. W. Callon"], title="Use of OSI IS-IS for routing in TCP/IP and dual environments",
                       venue="RFC 1195, Internet Engineering Task Force", year=1990, doi="10.17487/RFC1195"),
    "malkin1998": dict(kind="techreport", authors=["G. Malkin"], title="RIP version 2", venue="RFC 2453, Internet Engineering Task Force",
                       year=1998, doi="10.17487/RFC2453"),
    "atlas2008": dict(kind="techreport", authors=["A. Atlas", "A. Zinin"], title="Basic specification for IP fast reroute: Loop-free alternates",
                      venue="RFC 5286, Internet Engineering Task Force", year=2008, doi="10.17487/RFC5286"),
    "mcquillan1980": dict(kind="article", authors=["J. M. McQuillan", "I. Richer", "E. C. Rosen"],
                          title="The new routing algorithm for the ARPANET", venue="IEEE Transactions on Communications", volume="28",
                          number="5", pages="711-719", year=1980, doi="10.1109/TCOM.1980.1094721"),
    "garcia1993": dict(kind="article", authors=["J. J. Garcia-Luna-Aceves"], title="Loop-free routing using diffusing computations",
                       venue="IEEE/ACM Transactions on Networking", volume="1", number="1", pages="130-141", year=1993,
                       doi="10.1109/90.222913"),
    "fortz2000": dict(kind="inproceedings", authors=["B. Fortz", "M. Thorup"], title="Internet traffic engineering by optimizing OSPF weights",
                      venue="Proceedings of IEEE INFOCOM 2000", pages="519-528", year=2000, doi="10.1109/INFCOM.2000.832225"),
    "francois2005": dict(kind="article", authors=["P. Francois", "C. Filsfils", "J. Evans", "O. Bonaventure"],
                         title="Achieving sub-second IGP convergence in large IP networks", venue="ACM SIGCOMM Computer Communication Review",
                         volume="35", number="3", pages="35-44", year=2005, doi="10.1145/1070873.1070877"),
    "kreutz2015": dict(kind="article", authors=["D. Kreutz", "F. M. V. Ramos", "P. E. Veríssimo", "C. E. Rothenberg", "S. Azodolmolky", "S. Uhlig"],
                       title="Software-defined networking: A comprehensive survey", venue="Proceedings of the IEEE", volume="103", number="1",
                       pages="14-76", year=2015, doi="10.1109/JPROC.2014.2371999"),
    "wang1996": dict(kind="article", authors=["Z. Wang", "J. Crowcroft"], title="Quality-of-service routing for supporting multimedia applications",
                     venue="IEEE Journal on Selected Areas in Communications", volume="14", number="7", pages="1228-1234", year=1996,
                     doi="10.1109/49.536364"),
    "yen1971": dict(kind="article", authors=["J. Y. Yen"], title="Finding the K shortest loopless paths in a network", venue="Management Science",
                    volume="17", number="11", pages="712-716", year=1971, doi="10.1287/mnsc.17.11.712"),
    "suurballe1984": dict(kind="article", authors=["J. W. Suurballe", "R. E. Tarjan"],
                          title="A quick method for finding shortest pairs of disjoint paths", venue="Networks", volume="14", number="2",
                          pages="325-336", year=1984, doi="10.1002/net.3230140209"),
    "handley2018": dict(kind="inproceedings", authors=["M. Handley"], title="Delay is not an option: Low latency routing in space",
                        venue="Proceedings of the 17th ACM Workshop on Hot Topics in Networks (HotNets)", pages="85-91", year=2018,
                        doi="10.1145/3286062.3286075"),
    # ------------------------------------------------------------ data, models, methodology
    "demetrescu2009": dict(kind="book", authors=["C. Demetrescu", "A. V. Goldberg", "D. S. Johnson (Eds.)"],
                           title="The Shortest Path Problem: Ninth DIMACS Implementation Challenge",
                           publisher="American Mathematical Society, DIMACS Series vol. 74", address="Providence, RI", year=2009,
                           doi="10.1090/dimacs/074"),
    "erdos1959": dict(kind="article", authors=["P. Erdős", "A. Rényi"], title="On random graphs I", venue="Publicationes Mathematicae (Debrecen)",
                      volume="6", pages="290-297", year=1959),
    "barabasi1999": dict(kind="article", authors=["A.-L. Barabási", "R. Albert"], title="Emergence of scaling in random networks", venue="Science",
                         volume="286", number="5439", pages="509-512", year=1999, doi="10.1126/science.286.5439.509"),
    "faloutsos1999": dict(kind="article", authors=["M. Faloutsos", "P. Faloutsos", "C. Faloutsos"],
                          title="On power-law relationships of the Internet topology", venue="ACM SIGCOMM Computer Communication Review",
                          volume="29", number="4", pages="251-262", year=1999, doi="10.1145/316194.316229"),
    "waxman1988": dict(kind="article", authors=["B. M. Waxman"], title="Routing of multipoint connections",
                       venue="IEEE Journal on Selected Areas in Communications", volume="6", number="9", pages="1617-1622", year=1988,
                       doi="10.1109/49.12889"),
    "johnson2002": dict(kind="incollection", authors=["D. S. Johnson"], title="A theoretician's guide to the experimental analysis of algorithms",
                        venue="Data Structures, Near Neighbor Searches, and Methodology: Fifth and Sixth DIMACS Implementation Challenges, DIMACS Series vol. 59",
                        publisher="American Mathematical Society", pages="215-250", year=2002, doi="10.1090/dimacs/059/11"),
    "sanders2009": dict(kind="incollection", authors=["P. Sanders"], title="Algorithm engineering - an attempt at a definition",
                        venue="Efficient Algorithms: Essays Dedicated to Kurt Mehlhorn on the Occasion of His 60th Birthday, LNCS 5760",
                        publisher="Springer", pages="321-340", year=2009, doi="10.1007/978-3-642-03456-5_22"),
}


def _authors_ieee(a):
    if len(a) == 1:
        return a[0]
    if len(a) == 2:
        return a[0] + " and " + a[1]
    return ", ".join(a[:-1]) + ", and " + a[-1]


def format_ieee(key):
    """IEEE-style reference as a list of (text, italic) runs."""
    r = REFS[key]
    k = r["kind"]
    runs = [(_authors_ieee(r["authors"]) + ", ", False)]
    tail = []
    if k == "book":
        runs.append((r["title"], True))
        if r.get("edition"):
            tail.append(r["edition"])
        tail.append(f"{r['address']}: {r['publisher']}" if r.get("address") else r["publisher"])
        tail.append(str(r["year"]))
    elif k == "article":
        runs.append((f"“{r['title']},” ", False))
        runs.append((r["venue"], True))
        if r.get("volume"):
            tail.append(f"vol. {r['volume']}")
        if r.get("number"):
            tail.append(f"no. {r['number']}")
        if r.get("pages"):
            tail.append(("pp. " if "-" in r["pages"] else "p. ") + r["pages"].replace("-", "–"))
        tail.append(str(r["year"]))
    elif k in ("inproceedings", "incollection"):
        runs.append((f"“{r['title']},” in ", False))
        runs.append((r["venue"], True))
        if r.get("publisher"):
            tail.append(r["publisher"])
        tail.append(str(r["year"]))
        if r.get("pages"):
            tail.append("pp. " + r["pages"].replace("-", "–"))
    else:  # techreport, misc
        runs.append((f"“{r['title']},” ", False))
        runs.append((r["venue"], False))
        tail.append(str(r["year"]))
    text = ", " + ", ".join(tail) if tail else ""
    if r.get("doi"):
        text += f", doi: {r['doi']}"
    elif r.get("url"):
        text += f". [Online]. Available: {r['url']}"
    runs.append((text + ".", False))
    return runs


def bibtex():
    out = []
    kind_map = {"article": "article", "inproceedings": "inproceedings", "book": "book", "incollection": "incollection",
                "techreport": "techreport", "misc": "misc"}
    for key, r in REFS.items():
        f = {"author": " and ".join(r["authors"]), "title": "{" + r["title"] + "}", "year": str(r["year"])}
        k = r["kind"]
        if k == "article":
            f["journal"] = r["venue"]
        elif k in ("inproceedings", "incollection"):
            f["booktitle"] = r["venue"]
        elif k == "techreport":
            f["institution"] = r["venue"]
        elif k == "misc":
            f["howpublished"] = r["venue"]
        for name in ("volume", "number", "publisher", "address", "edition", "doi", "url"):
            if r.get(name):
                f[name] = r[name]
        if r.get("pages"):
            f["pages"] = r["pages"].replace("-", "--")
        body = ",\n".join(f"  {a} = {{{b}}}" for a, b in f.items())
        out.append(f"@{kind_map[k]}{{{key},\n{body}\n}}")
    return "\n\n".join(out) + "\n"
