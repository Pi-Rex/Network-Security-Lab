# Which app is calling home?
### Follow these steps to arrive at the solution.
We run this tshark command:
    
    tshark -r capture-5.pcap `
    -Y "tls.handshake.type == 1" `
    -T fields `
    -e tcp.stream `
    -e frame.number `
    -e ip.src `
    -e tls.handshake.extensions_server_name `
    -e tls.handshake.ja4 `
    > clienthello.txt
It creates a file *clienthello.txt* were we can find the extracted informations.

To find the reference connection we search in [*clienthello.txt*](clienthello.txt):

    syncbridge.example

We obtain:

    105	1464	10.20.0.17	ba5d1c.syncbridge.example	t13d1516h2_8daaf6152771_9829734ff3cf
    
The reference fingerprint is:

    t13d1516h2_8daaf6152771_9829734ff3cf

To see the other domains that used this fingerprint we run this tshark command:
    
    tshark -r capture-5.pcap `
    -Y "tls.handshake.type == 1" `
    -T fields `
    -e tcp.stream `
    -e frame.number `
    -e ip.src `
    -e tls.handshake.extensions_server_name `
    -e tls.handshake.ja4 |
    Where-Object { $_ -like "*t13d1516h2_8daaf6152771_9829734ff3cf*" }

It gives us this result:

    1       17      10.20.0.17      ecb491.nrrtysfnn.example        t13d1516h2_8daaf6152771_9829734ff3cf
    24      334     10.20.0.17      695c97.jbjufbht.test    t13d1516h2_8daaf6152771_9829734ff3cf
    71      990     10.20.0.18      148205.earinkoy.test    t13d1516h2_8daaf6152771_9829734ff3cf
    105     1464    10.20.0.17      ba5d1c.syncbridge.example       t13d1516h2_8daaf6152771_9829734ff3cf
    149     2090    10.20.0.17      ae38f6.oamgtwtg.test    t13d1516h2_8daaf6152771_9829734ff3cf
    169     2374    10.20.0.18      4e3bdf.juivhwxp.test    t13d1516h2_8daaf6152771_9829734ff3cf
    217     3039    10.20.0.17      9d39c8.lhsoywsarj.example       t13d1516h2_8daaf6152771_9829734ff3cf
    265     3704    10.20.0.18      3b65a7.srpznoyqwte.test t13d1516h2_8daaf6152771_9829734ff3cf

We take the first six characters of the SNI and we reconstruct the flag: 

    ecb491695c97148205ba5d1cae38f64e3bdf9d39c83b65a7
