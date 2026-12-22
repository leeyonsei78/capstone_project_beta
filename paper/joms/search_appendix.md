### S12.1 Databases, interfaces, field tags and search dates
All searches were executed programmatically on the dates shown. Crossref was queried through its REST API with the bibliographic-relevance parameter `query.bibliographic` (no subject filter and no date filter, because relevance ranking already bounds the screened population to the top 20 records per query). arXiv was queried through its API with the `all:` field tag (all metadata fields) and the top 15 records per query. OpenAlex was queried with `search` and the filter `institutions.country_code:KR,publication_year:2015-2026`, top 25 records per query. A descriptive User-Agent identifying the review was sent with each request. Because Crossref relevance counts rest on lexical matching, the screening population was restricted to the top records per query, as stated in the Limitations.
| Round | Date (exact) | Interface | Field tag / filter | Records screened per query |
|---|---|---|---|---|
| 1 | 6 December 2026 | Crossref REST API; arXiv API | Crossref `query.bibliographic`; arXiv `search_query=all:` | Crossref 20; arXiv 15 |
| 2 | 13 December 2026 | Crossref REST API; arXiv API | Crossref `query.bibliographic`; arXiv `search_query=all:` | Crossref 20; arXiv 15 |
| 3 | 13 December 2026 | Crossref REST API (Korean queries); OpenAlex API | Crossref `query.bibliographic`; OpenAlex `search` + `filter=institutions.country_code:KR,publication_year:2015-2026` | Crossref 20; OpenAlex 25 |

### S12.2 All queries (Table S11)
:::table
id: s11
caption: Search strategies, rounds 1–3: interface, exact query string, parameters, records screened and date.
widths: 1.3, 1.7, 2.1, 4.6, 4.3, 1.3
size: 6.9
note: Query strings are reproduced exactly as issued; spelling, capitalisation and punctuation are unchanged. Records screened is the number of top-ranked records retained per query (Crossref 20, arXiv 15, OpenAlex 25). R3-OA-01 and R3-OA-02 failed with HTTP 504 after three retries and were not screened.
| ID | Round (date) | Interface | Exact query string | Field tag / parameters | Records screened |
| --- | --- | --- | --- | --- | --- |
| R1-CR-01 | 1 (6 Dec 2026) | Crossref REST API | insurance claim adjudication large language model | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-CR-02 | 1 (6 Dec 2026) | Crossref REST API | insurance underwriting machine learning | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-CR-03 | 1 (6 Dec 2026) | Crossref REST API | health insurance fraud detection rule-based machine learning | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-CR-04 | 1 (6 Dec 2026) | Crossref REST API | dental insurance claim utilization review | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-CR-05 | 1 (6 Dec 2026) | Crossref REST API | insurance claims automation systematic literature review | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-CR-06 | 1 (6 Dec 2026) | Crossref REST API | explainable artificial intelligence insurance | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-CR-07 | 1 (6 Dec 2026) | Crossref REST API | human-in-the-loop deferral expert decision support | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,author,type | 20 |
| R1-AX-01 | 1 (6 Dec 2026) | arXiv API | insurance claim adjudication benchmark | search_query=all:"<query>"; max_results=15; no date filter | 15 |
| R1-AX-02 | 1 (6 Dec 2026) | arXiv API | multi-agent LLM system failure taxonomy | search_query=all:"<query>"; max_results=15; no date filter | 15 |
| R2-CR-01 | 2 (13 Dec 2026) | Crossref REST API | insurance claim adjudication large language model | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-02 | 2 (13 Dec 2026) | Crossref REST API | insurance underwriting machine learning | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-03 | 2 (13 Dec 2026) | Crossref REST API | health insurance fraud detection rule-based machine learning | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-04 | 2 (13 Dec 2026) | Crossref REST API | dental insurance claim utilization review | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-05 | 2 (13 Dec 2026) | Crossref REST API | insurance claims automation systematic literature review | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-06 | 2 (13 Dec 2026) | Crossref REST API | explainable artificial intelligence insurance | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-07 | 2 (13 Dec 2026) | Crossref REST API | human-in-the-loop deferral expert decision support | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-08 | 2 (13 Dec 2026) | Crossref REST API | insurance fraud detection large language model | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-09 | 2 (13 Dec 2026) | Crossref REST API | on-premise local large language model financial services privacy | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-10 | 2 (13 Dec 2026) | Crossref REST API | prompt injection large language model integrated application | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-11 | 2 (13 Dec 2026) | Crossref REST API | large language model compared with rule-based baseline classification | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-CR-12 | 2 (13 Dec 2026) | Crossref REST API | insurance underwriting large language model agent | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R2-AX-01 | 2 (13 Dec 2026) | arXiv API | insurance claims large language model | search_query=all:"<query>"; max_results=15; no date filter | 15 |
| R2-AX-02 | 2 (13 Dec 2026) | arXiv API | insurance underwriting agent large language model | search_query=all:"<query>"; max_results=15; no date filter | 15 |
| R2-AX-03 | 2 (13 Dec 2026) | arXiv API | prompt injection defense LLM agents | search_query=all:"<query>"; max_results=15; no date filter | 15 |
| R2-AX-04 | 2 (13 Dec 2026) | arXiv API | local open-weight LLM deployment privacy enterprise | search_query=all:"<query>"; max_results=15; no date filter | 15 |
| R3-CR-01 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 보험사기 탐지 머신러닝 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-02 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 보험금 청구 심사 인공지능 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-03 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 보험 언더라이팅 머신러닝 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-04 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 보험 인수심사 인공지능 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-05 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 보험사기 적발 데이터마이닝 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-06 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 생성형 AI 보험 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-07 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 대규모 언어모델 금융 심사 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-08 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 프롬프트 인젝션 대규모 언어모델 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-09 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 금융 망분리 생성형 AI | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-CR-10 | 3 (13 Dec 2026) | Crossref REST API (Korean) | 자동차보험 사기 예측 | query.bibliographic; rows=20; no date filter; select=DOI,title,container-title,issued,type,abstract | 20 |
| R3-OA-01 | 3 (13 Dec 2026) | OpenAlex API | insurance fraud | search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25 | 0 (HTTP 504; 3 retries) |
| R3-OA-02 | 3 (13 Dec 2026) | OpenAlex API | insurance claims machine learning | search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25 | 0 (HTTP 504; 3 retries) |
| R3-OA-03 | 3 (13 Dec 2026) | OpenAlex API | underwriting machine learning | search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25 | 25 |
| R3-OA-04 | 3 (13 Dec 2026) | OpenAlex API | insurance artificial intelligence | search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25 | 25 |
| R3-OA-05 | 3 (13 Dec 2026) | OpenAlex API | 보험사기 | search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25 | 25 |
| R3-OA-06 | 3 (13 Dec 2026) | OpenAlex API | 보험 인공지능 | search; filter=institutions.country_code:KR,publication_year:2015-2026; per_page=25 | 25 |
:::

### S12.3 Copy-paste executable search requests (Table S12)
Each line below is the complete request sent for the corresponding query ID in Table S11 and can be pasted into any HTTP client (for example `curl`). Percent-encoding follows Python's `urllib.parse.quote` (UTF-8). Searches were run on the dates in Table S11.
:::table
id: s12
caption: Complete request URLs for all queries in Table S11 (copy-paste executable).
widths: 1.4, 15.0
size: 6.5
note: Prefix any line with `curl -s "` and suffix with `"` to execute it. Round-1 arXiv requests use http and round-2 requests use https, exactly as executed.
| ID | Request URL |
| --- | --- |
| R1-CR-01 | `https://api.crossref.org/works?query.bibliographic=insurance%20claim%20adjudication%20large%20language%20model&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-CR-02 | `https://api.crossref.org/works?query.bibliographic=insurance%20underwriting%20machine%20learning&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-CR-03 | `https://api.crossref.org/works?query.bibliographic=health%20insurance%20fraud%20detection%20rule-based%20machine%20learning&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-CR-04 | `https://api.crossref.org/works?query.bibliographic=dental%20insurance%20claim%20utilization%20review&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-CR-05 | `https://api.crossref.org/works?query.bibliographic=insurance%20claims%20automation%20systematic%20literature%20review&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-CR-06 | `https://api.crossref.org/works?query.bibliographic=explainable%20artificial%20intelligence%20insurance&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-CR-07 | `https://api.crossref.org/works?query.bibliographic=human-in-the-loop%20deferral%20expert%20decision%20support&rows=20&select=DOI,title,container-title,issued,author,type` |
| R1-AX-01 | `http://export.arxiv.org/api/query?search_query=all%3Ainsurance%20claim%20adjudication%20benchmark&max_results=15` |
| R1-AX-02 | `http://export.arxiv.org/api/query?search_query=all%3Amulti-agent%20LLM%20system%20failure%20taxonomy&max_results=15` |
| R2-CR-01 | `https://api.crossref.org/works?query.bibliographic=insurance%20claim%20adjudication%20large%20language%20model&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-02 | `https://api.crossref.org/works?query.bibliographic=insurance%20underwriting%20machine%20learning&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-03 | `https://api.crossref.org/works?query.bibliographic=health%20insurance%20fraud%20detection%20rule-based%20machine%20learning&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-04 | `https://api.crossref.org/works?query.bibliographic=dental%20insurance%20claim%20utilization%20review&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-05 | `https://api.crossref.org/works?query.bibliographic=insurance%20claims%20automation%20systematic%20literature%20review&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-06 | `https://api.crossref.org/works?query.bibliographic=explainable%20artificial%20intelligence%20insurance&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-07 | `https://api.crossref.org/works?query.bibliographic=human-in-the-loop%20deferral%20expert%20decision%20support&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-08 | `https://api.crossref.org/works?query.bibliographic=insurance%20fraud%20detection%20large%20language%20model&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-09 | `https://api.crossref.org/works?query.bibliographic=on-premise%20local%20large%20language%20model%20financial%20services%20privacy&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-10 | `https://api.crossref.org/works?query.bibliographic=prompt%20injection%20large%20language%20model%20integrated%20application&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-11 | `https://api.crossref.org/works?query.bibliographic=large%20language%20model%20compared%20with%20rule-based%20baseline%20classification&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-CR-12 | `https://api.crossref.org/works?query.bibliographic=insurance%20underwriting%20large%20language%20model%20agent&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R2-AX-01 | `https://export.arxiv.org/api/query?search_query=all%3Ainsurance%20claims%20large%20language%20model&max_results=15` |
| R2-AX-02 | `https://export.arxiv.org/api/query?search_query=all%3Ainsurance%20underwriting%20agent%20large%20language%20model&max_results=15` |
| R2-AX-03 | `https://export.arxiv.org/api/query?search_query=all%3Aprompt%20injection%20defense%20LLM%20agents&max_results=15` |
| R2-AX-04 | `https://export.arxiv.org/api/query?search_query=all%3Alocal%20open-weight%20LLM%20deployment%20privacy%20enterprise&max_results=15` |
| R3-CR-01 | `https://api.crossref.org/works?query.bibliographic=%EB%B3%B4%ED%97%98%EC%82%AC%EA%B8%B0%20%ED%83%90%EC%A7%80%20%EB%A8%B8%EC%8B%A0%EB%9F%AC%EB%8B%9D&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-02 | `https://api.crossref.org/works?query.bibliographic=%EB%B3%B4%ED%97%98%EA%B8%88%20%EC%B2%AD%EA%B5%AC%20%EC%8B%AC%EC%82%AC%20%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-03 | `https://api.crossref.org/works?query.bibliographic=%EB%B3%B4%ED%97%98%20%EC%96%B8%EB%8D%94%EB%9D%BC%EC%9D%B4%ED%8C%85%20%EB%A8%B8%EC%8B%A0%EB%9F%AC%EB%8B%9D&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-04 | `https://api.crossref.org/works?query.bibliographic=%EB%B3%B4%ED%97%98%20%EC%9D%B8%EC%88%98%EC%8B%AC%EC%82%AC%20%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-05 | `https://api.crossref.org/works?query.bibliographic=%EB%B3%B4%ED%97%98%EC%82%AC%EA%B8%B0%20%EC%A0%81%EB%B0%9C%20%EB%8D%B0%EC%9D%B4%ED%84%B0%EB%A7%88%EC%9D%B4%EB%8B%9D&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-06 | `https://api.crossref.org/works?query.bibliographic=%EC%83%9D%EC%84%B1%ED%98%95%20AI%20%EB%B3%B4%ED%97%98&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-07 | `https://api.crossref.org/works?query.bibliographic=%EB%8C%80%EA%B7%9C%EB%AA%A8%20%EC%96%B8%EC%96%B4%EB%AA%A8%EB%8D%B8%20%EA%B8%88%EC%9C%B5%20%EC%8B%AC%EC%82%AC&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-08 | `https://api.crossref.org/works?query.bibliographic=%ED%94%84%EB%A1%AC%ED%94%84%ED%8A%B8%20%EC%9D%B8%EC%A0%9D%EC%85%98%20%EB%8C%80%EA%B7%9C%EB%AA%A8%20%EC%96%B8%EC%96%B4%EB%AA%A8%EB%8D%B8&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-09 | `https://api.crossref.org/works?query.bibliographic=%EA%B8%88%EC%9C%B5%20%EB%A7%9D%EB%B6%84%EB%A6%AC%20%EC%83%9D%EC%84%B1%ED%98%95%20AI&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-CR-10 | `https://api.crossref.org/works?query.bibliographic=%EC%9E%90%EB%8F%99%EC%B0%A8%EB%B3%B4%ED%97%98%20%EC%82%AC%EA%B8%B0%20%EC%98%88%EC%B8%A1&rows=20&select=DOI,title,container-title,issued,type,abstract` |
| R3-OA-01 | `https://api.openalex.org/works?search=insurance%20fraud&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25` |
| R3-OA-02 | `https://api.openalex.org/works?search=insurance%20claims%20machine%20learning&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25` |
| R3-OA-03 | `https://api.openalex.org/works?search=underwriting%20machine%20learning&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25` |
| R3-OA-04 | `https://api.openalex.org/works?search=insurance%20artificial%20intelligence&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25` |
| R3-OA-05 | `https://api.openalex.org/works?search=%EB%B3%B4%ED%97%98%EC%82%AC%EA%B8%B0&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25` |
| R3-OA-06 | `https://api.openalex.org/works?search=%EB%B3%B4%ED%97%98%20%EC%9D%B8%EA%B3%B5%EC%A7%80%EB%8A%A5&filter=institutions.country_code:KR,publication_year:2015-2026&per_page=25` |
:::
