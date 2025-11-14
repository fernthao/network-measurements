#!/bin/bash

INPUT="sites.csv"
OUT="results"
mkdir -p "$OUT/ping_v4" "$OUT/ping_v6" "$OUT/tr_v4" "$OUT/tr_v6" "$OUT/tr_UDP" "$OUT/dig_yaml" "$OUT/curl_http" "$OUT/curl_https" 

# read "rank,host" per line
while IFS=',' read -r rank host; do
    # trim carriage return
    host=$(echo "$host" | tr -d '\r')

    # ping IPv4
    ping -c 30 -i 1 -D "$host" \
        > "$OUT/ping_v4/${host}.txt" 2>&1
    sleep 1

    # ping IPv6
    ping6 -c 30 -i 1 -D "$host" \
        > "$OUT/ping_v6/${host}.txt" 2>&1
    sleep 1

    # traceroute IPv4
    traceroute -n -w 2 -q 1 "$host" \
        > "$OUT/tr_v4/${host}.txt" 2>&1
    sleep 1

    # traceroute IPv6
    traceroute6 -n -w 2 -q 1 "$host" \
        > "$OUT/tr_v6/${host}.txt" 2>&1
    sleep 1

    # traceroute UDP
    traceroute -n -w 2 -q 1 -U "$host" \
        > "$OUT/tr_UDP/${host}.txt" 2>&1 
    sleep 1

    # dig YAML A
    dig +yaml "$host" A \
        > "$OUT/dig_yaml/${host}.yaml" 2>&1
    sleep 1

    # curl HTTP (JSON metrics + headers)
    /snap/bin/curl -s -L \
         -w "%output{$OUT/curl_http/${host}_info.json}%{json}%output{$OUT/curl_http/${host}_hdrs.json}%{header_json}" \
         -o /dev/null \
         "http://$host" \
	 2> "$OUT/curl_http/${host}_err.log"
	  
    sleep 1
	
   # curl HTTPS (JSON metrics + headers)
    /snap/bin/curl -s -L \
	  -w "%output{$OUT/curl_https/${host}_info.json}%{json}%output{$OUT/curl_https/${host}_hdrs.json}%{header_json}" \
	  -o /dev/null \
          "https://$host"
	 2> "$OUT/curl_https/${host}_err.log"
	  
    sleep 1

done < "$INPUT"
