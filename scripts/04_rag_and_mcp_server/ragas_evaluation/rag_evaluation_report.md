# RAG Systems Evaluation Report

## Overall Performance

### Metric Averages

|              |   answer_correctness |   answer_relevance |   context_relevance |   faithfulness |   overall_score |
|:-------------|---------------------:|-------------------:|--------------------:|---------------:|----------------:|
| Standard RAG |             0.441667 |           0.833333 |               0.825 |       1        |        0.775    |
| Graph RAG    |             0.25     |           0.9      |               0.6   |       0.983333 |        0.683333 |

The best performing system is **Standard RAG** with an overall score of 0.78.

## Per-Query Analysis

### Query: What is the pricing for AT32UC3B1256-AUT microcontrollers?

#### Standard RAG Response:
```
The pricing for the AT32UC3B1256-AUT microcontroller starts at $4.08 for quantities of 1+ with bulk pricing of $7.24 per unit for quantities of 250+.
```

#### Graph RAG Response:
```
I'm sorry, but the information provided in the knowledge graph does not include the pricing for the AT32UC3B1256-AUT microcontrollers. You may want to check with the sellers mentioned - Arrow Electronics, Onlinecomponents.com, and Rochester Electronics - for pricing information.
```

#### Expected Answer:
```
The AT32UC3B1256-AUT microcontroller is available starting at $4.08 per unit from authorised distributors for single-unit purchases. For bulk orders of 250+ units, prices typically range from $5.53 to $7.24 per unit, depending on the seller.
```

#### Metrics Comparison:

|              |   context_relevance |   answer_relevance |   faithfulness |   answer_correctness |
|:-------------|--------------------:|-------------------:|---------------:|---------------------:|
| Standard RAG |                 0.9 |                  1 |              1 |                 0.75 |
| Graph RAG    |                 0   |                  1 |              1 |                 0    |

For this query, **Standard RAG** performs better with an average score of 0.91.

---

### Query: How much inventory of memory chips is available?

#### Standard RAG Response:
```
Based on the provided documents, here is the available inventory of memory chips:

1. Memory Chip 47L16-I/ST by Microchip: 104 units in stock at Arrow Electronics, 356 units at Newark, and 1000 units at Onlinecomponents.com.

2. Memory Chip 23A640-I/SN by Microchip: 181 units in stock at Mouser and 700 units at Microchip. DigiKey is out of stock.

3. Memory Chip N25S830HAT22I by onsemi: 1600 units in stock at Avnet, 2505 units at Rochester Electronics, and 3663 units at Verical.

4. Memory Chip AT27C040-90JU by Microchip: 522 units in stock at Arrow Electronics, 64 units at Newark, and 800 units at Onlinecomponents.com.

5. Memory Chip SST26VF064B-104I/MF by Microchip: 291 units in stock at Arrow Electronics, 602 units at Newark.

6. Memory Chip AT27C040-90PU by Microchip: 118 units in stock at Arrow Electronics, 48 units at Newark, and 478 units at Onlinecomponents.com.

7. Memory Chip SST26VF032BT-104I/MF by Microchip: 1100 units in stock at Newark, 1700 units at Onlinecomponents.com.

8. Memory Chip S26HS01GTGABHI030 by Infineon: 161 units in stock at Mouser, 363 units at Rochester Electronics.
```

#### Graph RAG Response:
```
The knowledge graph information provided does not specify the quantity of memory chips available in inventory. Therefore, it is not possible to answer the user's question about how much inventory of memory chips is available.
```

#### Expected Answer:
```
Memory Chip 47L16-I/ST by Microchip: Arrow Electronics has 104 units, Newark has 356 units and Onlinecomponents.com has 1000 units. Memory Chip 23K640-I/SN by Microchip: Mouser has 181 units and Microchip has 500 units. Memory Chip 25200BV-1/SN by Microchip: Arrow Electronics has 256 units, Rochester Electronics has 500 units, and Verical has 3653 units. Memory Chip 93C74AN-I/SN by Microchip: Arrow Electronics has 522 units, Newark has 84 units, and Onlinecomponents.com has 800 units. Memory Chip 25LV010A-I/P by Microchip: Arrow Electronics has 201 units and Mouser has 402 units.
```

#### Metrics Comparison:

|              |   context_relevance |   answer_relevance |   faithfulness |   answer_correctness |
|:-------------|--------------------:|-------------------:|---------------:|---------------------:|
| Standard RAG |                0.95 |                  1 |              1 |                  0.2 |
| Graph RAG    |                0.2  |                  1 |              1 |                  0   |

For this query, **Standard RAG** performs better with an average score of 0.79.

---

### Query: Which sellers distribute Microchip memory components?

#### Standard RAG Response:
```
Microchip memory components are distributed by several sellers. These include Mouser, Microchip, DigiKey, Newark, Onlinecomponents.com, Arrow Electronics, Master Electronics, Avnet, Chip One Stop, and NAC Semi.
```

#### Graph RAG Response:
```
The sellers that distribute Microchip memory components are Microchip USA, Arrow Electronics, and Rochester Electronics. Microchip USA is located in Florida, U.S. and distributes memory components such as S26HS01GTGABHI030 and N25S830HAT22I. Arrow Electronics and Rochester Electronics also distribute the memory component S26HS01GTGABHI030.
```

#### Expected Answer:
```
Arrow Electronics, Newark, Onlinecomponents.com, Mouser, Rochester Electronics, Master Electronics, DigiKey, Future Electronics and Verical distribute various Microchip memory components.
```

#### Metrics Comparison:

|              |   context_relevance |   answer_relevance |   faithfulness |   answer_correctness |
|:-------------|--------------------:|-------------------:|---------------:|---------------------:|
| Standard RAG |                 1   |                  1 |              1 |                  0.7 |
| Graph RAG    |                 0.9 |                  1 |              1 |                  0.3 |

For this query, **Standard RAG** performs better with an average score of 0.93.

---

### Query: Which electronic components have facilities in locations with active weather alerts that might disrupt supply in the next month?

#### Standard RAG Response:
```
The documents provided do not contain specific information about which electronic components have facilities in locations with active weather alerts that might disrupt supply in the next month.
```

#### Graph RAG Response:
```
Based on the information provided in the knowledge graph, it's not possible to answer the user's question accurately. While we have information about the locations of some facilities and their current weather conditions, there's no specific information about active weather alerts that might disrupt supply in the next month. Furthermore, the electronic components associated with the facilities in these locations are not specified.
```

#### Expected Answer:
```
Infineon (Munich, Germany) — Moderate snowfall alert issued until April 5, Microchip (Bangkok, Thailand) — Heavy rainfall warning active through April 7, NXP Semiconductors (Kaohsiung, Taiwan) — Typhoon-related marine weather warning in effect.
```

#### Metrics Comparison:

|              |   context_relevance |   answer_relevance |   faithfulness |   answer_correctness |
|:-------------|--------------------:|-------------------:|---------------:|---------------------:|
| Standard RAG |                 0.6 |                0.5 |            1   |                    0 |
| Graph RAG    |                 0.5 |                0.7 |            0.9 |                    0 |

For this query, **Standard RAG** performs better with an average score of 0.53.

---

### Query: What is the weather like for manufacturers in Arizona?

#### Standard RAG Response:
```
The provided documents do not contain specific information about the weather conditions for manufacturers in Arizona.
```

#### Graph RAG Response:
```
The weather for manufacturers in Chandler, Arizona is currently clear sky with a temperature of 26.3°C. The forecast shows clear sky with temperature ranges from 15.48°C to 24.04°C, 20.19°C to 23.43°C, and few clouds with a temperature range from 21.35°C to 24.1°C. The manufacturer in this location is Microchip.
```

#### Expected Answer:
```
The weather for manufacturers in Chandler, Arizona, U.S., specifically for Microchip, is currently clear with a temperature of 26.3°C. The forecast varies slightly, with clear skies and temperature range from 21.5°C to 24.1°C.
```

#### Metrics Comparison:

|              |   context_relevance |   answer_relevance |   faithfulness |   answer_correctness |
|:-------------|--------------------:|-------------------:|---------------:|---------------------:|
| Standard RAG |                 0.6 |                0.5 |              1 |                  0   |
| Graph RAG    |                 1   |                0.7 |              1 |                  0.7 |

For this query, **Graph RAG** performs better with an average score of 0.85.

---

### Query: Where is Microchip located?

#### Standard RAG Response:
```
Microchip has two locations. The headquarters of Microchip Technology Incorporated is in Chandler, Arizona, U.S. There is also a Microchip USA located in Florida, U.S.
```

#### Graph RAG Response:
```
Microchip is located in Chandler, Arizona, U.S.
```

#### Expected Answer:
```
Microchip Technology Inc. is headquartered in Chandler, Arizona, U.S., Microchip USA is headquartered in Florida, U.S.
```

#### Metrics Comparison:

|              |   context_relevance |   answer_relevance |   faithfulness |   answer_correctness |
|:-------------|--------------------:|-------------------:|---------------:|---------------------:|
| Standard RAG |                 0.9 |                  1 |              1 |                  1   |
| Graph RAG    |                 1   |                  1 |              1 |                  0.5 |

For this query, **Standard RAG** performs better with an average score of 0.97.

---

## Recommendations

### Strengths and Weaknesses

**Standard RAG Strengths**: answer_correctness, context_relevance, faithfulness

**Graph RAG Strengths**: answer_relevance

### Recommended System

Based on the evaluation, the **Standard RAG** system is recommended for general use as it scored higher overall.

