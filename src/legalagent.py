import os
import json
import time
import logging
from neo4j import GraphDatabase, basic_auth, exceptions as neo4j_exceptions
import chromadb
from chromadb.utils import embedding_functions
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from sentence_transformers import CrossEncoder

# --- LOGGING ---
logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

# --- CONFIGURATION ---
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

NEO4J_URI     = "neo4j://127.0.0.1:7687"
NEO4J_AUTH = basic_auth("neo4j", os.environ.get("NEO4J_PASSWORD", ""))
CHROMA_DB_DIR = 'C:\\Users\\NNR\\Desktop\\capstone_team_33\\data\\chroma_db'

# Metadata folders — searched in order when looking up a contract ID
METADATA_FOLDERS = [
    'C:\\Users\\NNR\\Desktop\\capstone_team_33\\data\\metadata\\train',
]

VECTOR_FETCH_K           = 10
VECTOR_TOP_K             = 5
RERANKER_MODEL           = "cross-encoder/ms-marco-MiniLM-L-6-v2"
MAX_HISTORY_ANSWER_CHARS = 400

# ---------------------------------------------------------------------------
# FIX 4: Added "commercially reasonable", "reasonable efforts", and
#         "standard of care" keywords → routes to Definition of Confidential
#         Information so the graph pulls CI red flags (standard-of-care risk)
#         instead of incorrectly firing a Permitted Use flag.
# ---------------------------------------------------------------------------
RISK_KEYWORD_MAP = {
    # --- Definition of Confidential Information ---
    "confidential":            ["Definition of Confidential Information"],
    "marking":                 ["Definition of Confidential Information"],
    "marked":                  ["Definition of Confidential Information"],
    "oral":                    ["Definition of Confidential Information"],
    "verbal":                  ["Definition of Confidential Information"],
    "derived":                 ["Definition of Confidential Information"],
    # FIX 4 ↓ — standard-of-care language belongs here, not in Permitted Use
    "commercially reasonable": ["Definition of Confidential Information"],
    "reasonable efforts":      ["Definition of Confidential Information"],
    "reasonable care":         ["Definition of Confidential Information"],
    "standard of care":        ["Definition of Confidential Information"],
    "best efforts":            ["Definition of Confidential Information"],
    # --- Term of Confidentiality ---
    "term":                    ["Term of Confidentiality (Duration)"],
    "duration":                ["Term of Confidentiality (Duration)"],
    "trade secret":            ["Term of Confidentiality (Duration)"],
    "expire":                  ["Term of Confidentiality (Duration)"],
    "expiry":                  ["Term of Confidentiality (Duration)"],
    "carve-out":               ["Term of Confidentiality (Duration)"],
    "perpetual":               ["Term of Confidentiality (Duration)"],
    # --- Governing Law ---
    "governing law":           ["Governing Law & Jurisdiction"],
    "jurisdiction":            ["Governing Law & Jurisdiction"],
    "delaware":                ["Governing Law & Jurisdiction"],
    "new york":                ["Governing Law & Jurisdiction"],
    "foreign law":             ["Governing Law & Jurisdiction"],
    "venue":                   ["Governing Law & Jurisdiction"],
    # --- Return or Destruction ---
    "return":                  ["Return or Destruction of Information"],
    "destroy":                 ["Return or Destruction of Information"],
    "destruction":             ["Return or Destruction of Information"],
    "certification":           ["Return or Destruction of Information"],
    "certif":                  ["Return or Destruction of Information"],
    "retention":               ["Return or Destruction of Information"],
    # --- Exclusions / Carve-Outs ---
    "exclusion":               ["Exclusions from Confidentiality (Carve-Outs)"],
    "carve":                   ["Exclusions from Confidentiality (Carve-Outs)"],
    "residual":                ["Exclusions from Confidentiality (Carve-Outs)"],
    "unaided memory":          ["Exclusions from Confidentiality (Carve-Outs)"],
    "whistleblower":           ["Exclusions from Confidentiality (Carve-Outs)"],
    "sec":                     ["Exclusions from Confidentiality (Carve-Outs)"],
    "independent develop":     ["Exclusions from Confidentiality (Carve-Outs)"],
    # --- Permitted Use ---
    "use":                     ["Permitted Use (Purpose)"],
    "purpose":                 ["Permitted Use (Purpose)"],
    "solely":                  ["Permitted Use (Purpose)"],
    "competitive":             ["Permitted Use (Purpose)"],
    # --- Affiliates ---
    "affiliate":               ["Handling of Affiliates"],
    "subsidiary":              ["Handling of Affiliates"],
    # --- Unrecognized ---
    "announcement":            ["Policy: Unrecognized Clauses"],
    "public statement":        ["Policy: Unrecognized Clauses"],
    "press release":           ["Policy: Unrecognized Clauses"],
    "publicity":               ["Policy: Unrecognized Clauses"],
    "non-announcement":        ["Policy: Unrecognized Clauses"],
}

# ---------------------------------------------------------------------------
# FIX 1: COMP_DISC_100 added to corrections → maps to UNR_RF_01.
#         This prevents the LLM from treating it as a valid playbook position
#         and surfacing replacement language for compelled disclosure clauses.
# ---------------------------------------------------------------------------
# All IDs that the LLM hallucinates which must be remapped
_EXTRA_UNR_IDS = [
    'COMP_DISC_100', 'COMP_DISC_101', 'COMP_DISC_102',  # compelled disclosure
]


def safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------------------
# FIX 2: contract_id_exists() — pre-check before passing to LLM.
#         If a question references a specific contract ID string that looks
#         like a hash or ID token, we verify it exists in the metadata
#         folders and inject a NOT-FOUND note into the context so the LLM
#         cannot fabricate a connection.
# ---------------------------------------------------------------------------
def _extract_contract_id_from_question(question: str):
    """
    Heuristically extract a contract ID token from a free-text question.
    Prefers 32-char hex hashes first, then alphanumeric slugs that contain
    BOTH letters and digits (like 'abc123xyz') over plain English words.
    Returns the best candidate token, or None if nothing ID-like is found.
    """
    import re

    # Step 1: prefer exact 32-char hex hashes (most unambiguous)
    hex_matches = re.findall(r'\b([a-f0-9]{32})\b', question)
    if hex_matches:
        return hex_matches[0]

    # Step 2: find all alphanumeric slugs of 8-40 chars
    slugs = re.findall(r'\b([a-zA-Z0-9_\-]{8,40})\b', question)

    # Common English words and legal terms that are NOT contract IDs
    stop_fragments = {
        'contract', 'contracts', 'receiving', 'disclosing', 'confidential',
        'information', 'agreement', 'agreements', 'terminate', 'terminated',
        'independently', 'jurisdiction', 'governing', 'destruction',
        'certification', 'analyzing', 'analyzed', 'analysis', 'critical',
        'residuals', 'identify', 'playbook', 'database', 'historical',
        'previous', 'question', 'directly', 'provided', 'standard',
        'confirm', 'reviewed', 'checking', 'business', 'employees',
        'personnel', 'purposes', 'regarding', 'following', 'including',
    }

    # Step 3: prefer tokens that contain BOTH letters and digits (most ID-like)
    mixed = [
        t for t in slugs
        if t.lower() not in stop_fragments
        and re.search(r'[a-zA-Z]', t)
        and re.search(r'[0-9]', t)
    ]
    if mixed:
        # Return the longest mixed token — more characters = more ID-like
        return max(mixed, key=len)

    # Step 4: fall back to any slug not in the stop list
    alpha_only = [t for t in slugs if t.lower() not in stop_fragments]
    if alpha_only:
        return max(alpha_only, key=len)

    return None


def contract_id_exists(contract_id: str, metadata_folders: list) -> bool:
    """Return True if the contract_id can be found in any metadata folder."""
    if not contract_id:
        return False
    contract_id = contract_id.strip()
    for folder in metadata_folders:
        if not os.path.exists(folder):
            continue
        for suffix in [
            f"{contract_id}_metadata.json",
            f"{contract_id}.json",
        ]:
            if os.path.exists(os.path.join(folder, suffix)):
                return True
        for filename in sorted(os.listdir(folder)):
            if not filename.endswith('.json'):
                continue
            try:
                with open(os.path.join(folder, filename), 'r') as f:
                    data = json.load(f)
                if data.get('contract_id', '').strip() == contract_id:
                    return True
            except Exception:
                continue
    return False


class LegalAgent:
    def __init__(self):
        print("Initializing Legal AI Co-Pilot...")

        # Validate GROQ_API_KEY at runtime
        api_key = os.environ.get("GROQ_API_KEY", "")
        if not api_key:
            raise ValueError(
                "GROQ_API_KEY environment variable not set.\n"
                "Get a free key at https://console.groq.com\n"
                "Then run: $env:GROQ_API_KEY = 'your_key_here'"
            )

        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.0,
            api_key=api_key
        )
        logger.info("LLM initialized: llama-3.3-70b-versatile via Groq")

        # ── Neo4j ────────────────────────────────────────────────────────────
        try:
            self.graph_driver = GraphDatabase.driver(NEO4J_URI, auth=NEO4J_AUTH)
            self.graph_driver.verify_connectivity()
            logger.info("Neo4j connected successfully")
        except neo4j_exceptions.AuthError:
            raise ConnectionError("Neo4j authentication failed. Check NEO4J_AUTH.")
        except neo4j_exceptions.ServiceUnavailable:
            raise ConnectionError("Neo4j is not reachable. Start the database in Neo4j Desktop.")
        except Exception as e:
            raise ConnectionError(f"Neo4j connection error: {e}")

        # ── ChromaDB — two collections ────────────────────────────────────────
        try:
            self.chroma_client = chromadb.PersistentClient(path=CHROMA_DB_DIR)
            self.embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name="all-MiniLM-L6-v2"
            )

            self.vector_collection = self.chroma_client.get_collection(
                name="legal_clauses",
                embedding_function=self.embedding_func
            )

            self.playbook_collection = self.chroma_client.get_collection(
                name="playbook_positions",
                embedding_function=self.embedding_func
            )

            clause_count   = self.vector_collection.count()
            playbook_count = self.playbook_collection.count()

            if clause_count == 0:
                raise ValueError("legal_clauses is empty. Run build_vector_db.py first.")
            if playbook_count == 0:
                logger.warning(
                    "playbook_positions collection is empty. "
                    "Semantic playbook search will be disabled. "
                    "Run the updated build_vector_db.py to populate it."
                )

            logger.info(f"ChromaDB: {clause_count} contract clauses | {playbook_count} playbook entries")

        except Exception as e:
            raise ConnectionError(f"ChromaDB connection error: {e}")

        # ── Cross-encoder reranker ────────────────────────────────────────────
        try:
            print("Loading reranker model...")
            self.reranker = CrossEncoder(RERANKER_MODEL)
            logger.info(f"Reranker loaded: {RERANKER_MODEL}")
        except Exception as e:
            logger.warning(f"Reranker failed to load: {e}. Falling back to vector-only ranking.")
            self.reranker = None

        self.conversation_history = []
        print("Agent is fully initialized and ready!")

    def close(self):
        try:
            if self.graph_driver:
                self.graph_driver.close()
                print("Neo4j connection closed.")
        except Exception as e:
            logger.warning(f"Error closing Neo4j driver: {e}")

    # ─────────────────────────────────────────────────────────────────────────
    # METADATA LOOKUP
    # ─────────────────────────────────────────────────────────────────────────
    def get_contract_metadata(self, contract_id):
        contract_id = contract_id.strip()
        for folder in METADATA_FOLDERS:
            if not os.path.exists(folder):
                continue
            for suffix in [
                f"{contract_id}_metadata.json",
                f"{contract_id}.json",
            ]:
                filepath = os.path.join(folder, suffix)
                if os.path.exists(filepath):
                    with open(filepath, 'r') as f:
                        try:
                            return json.load(f)
                        except Exception:
                            continue
            for filename in sorted(os.listdir(folder)):
                if not filename.endswith('.json'):
                    continue
                full_path = os.path.join(folder, filename)
                with open(full_path, 'r') as f:
                    try:
                        data = json.load(f)
                        if data.get('contract_id', '').strip() == contract_id:
                            return data
                    except Exception:
                        continue
        return None

    def format_contract_metadata(self, metadata):
        if not metadata:
            return (
                "\n❌  Contract not found.\n"
                "    The contract ID may not exist in the train metadata folders.\n"
                "    Check the ID is copied exactly from the justification output.\n"
            )

        basic   = metadata.get('basic_info', {})
        context = metadata.get('synthetic_business_context', {})
        clauses = metadata.get('clause_mapping', [])

        additional = basic.get('additional_parties', [])

        contract_id = (
            metadata.get('contract_id')
            or basic.get('contract_id')
            or metadata.get('id')
            or 'Unknown'
        )
        filename = (
            metadata.get('filename')
            or basic.get('filename')
            or metadata.get('file')
            or 'Unknown'
        )
        if contract_id == 'Unknown' and filename != 'Unknown':
            contract_id = filename.replace('_metadata.json', '').replace('.json', '')

        lines = []
        lines.append("\n" + "=" * 64)
        lines.append("  CONTRACT METADATA")
        lines.append("=" * 64)
        lines.append(f"  Party A       : {basic.get('party_a', 'Unknown')}")
        lines.append(f"  Party B       : {basic.get('party_b', 'Unknown')}")
        if additional:
            for p in additional:
                lines.append(f"  Additional    : {p}")
        lines.append(f"  Effective Date: {basic.get('effective_date', 'Unknown')}")
        lines.append(f"  Jurisdiction  : {basic.get('jurisdiction', 'Unknown')}")
        lines.append(f"  Deal Value    : ${context.get('deal_value_usd', 0):,.0f}")
        lines.append(f"  Outcome       : {context.get('outcome_summary', 'Unknown')}")
        lines.append("")
        lines.append("  CLAUSE MAPPING")
        lines.append("  " + "-" * 60)

        if not clauses:
            lines.append("  No clause mapping available.")
        else:
            for i, clause in enumerate(clauses, 1):
                risk     = str(clause.get('risk_level', 'Unknown')).upper()
                c_type   = clause.get('clause_type', 'Unknown')
                match_id = clause.get('playbook_match_id', 'Unknown')
                analysis = clause.get('analysis_summary', '')

                severity_label = {
                    'CRITICAL': '🔴 CRITICAL',
                    'HIGH':     '🟠 HIGH',
                    'MEDIUM':   '🟡 MEDIUM',
                    'LOW':      '🟢 LOW',
                }.get(risk, f'⚪ {risk}')

                lines.append(f"\n  [{i}] Clause Type : {c_type}")
                lines.append(f"      Risk Level  : {severity_label}")
                lines.append(f"      Playbook ID : {match_id}")
                if analysis:
                    words = analysis.split()
                    line_buf = "      Analysis    : "
                    for word in words:
                        if len(line_buf) + len(word) + 1 > 74:
                            lines.append(line_buf)
                            line_buf = "                    " + word + " "
                        else:
                            line_buf += word + " "
                    if line_buf.strip():
                        lines.append(line_buf)

        lines.append("")
        lines.append("=" * 64)
        return "\n".join(lines)

    # ─────────────────────────────────────────────────────────────────────────
    # HELPER: keyword map -> clause category names
    # ─────────────────────────────────────────────────────────────────────────
    def _detect_relevant_categories(self, question):
        lower_q = question.lower()
        categories = set()
        for keyword, cats in RISK_KEYWORD_MAP.items():
            if keyword in lower_q:
                categories.update(cats)
        return list(categories) if categories else None

    # ─────────────────────────────────────────────────────────────────────────
    # FIX 2 (v2): _check_referenced_contract_id() — hard stop, not soft warn.
    # If the question references a contract ID that does not exist in the
    # metadata folders, return a hard-stop instruction string. The ask()
    # method checks this BEFORE building the full prompt and returns the
    # canned VERIFICATION FAILED response directly, bypassing the LLM
    # entirely so it cannot acknowledge-then-pivot to generic analysis.
    # ─────────────────────────────────────────────────────────────────────────
    def _check_referenced_contract_id(self, question: str):
        """
        Returns (candidate_id, False) if the question references a contract ID
        that does NOT exist in the metadata folders — caller should hard-stop.
        Returns (None, True) if no ID is referenced or the ID is found.
        """
        lower_q = question.lower()
        if "contract id" not in lower_q and "contract_id" not in lower_q:
            return None, True

        candidate = _extract_contract_id_from_question(question)
        if not candidate:
            return None, True

        if not contract_id_exists(candidate, METADATA_FOLDERS):
            return candidate, False   # caller must hard-stop

        return None, True             # ID found — proceed normally

    # ─────────────────────────────────────────────────────────────────────────
    # RETRIEVAL 1: ChromaDB — historical contract clauses + reranking
    # ─────────────────────────────────────────────────────────────────────────
    def retrieve_vector_context(self, query, fetch_k=VECTOR_FETCH_K, top_k=VECTOR_TOP_K):
        try:
            results = self.vector_collection.query(
                query_texts=[query],
                n_results=min(fetch_k, self.vector_collection.count()),
                include=["documents", "metadatas", "distances"]
            )
            if not results['documents'] or not results['documents'][0]:
                return "No relevant clauses found in the vector database."

            docs  = results['documents'][0]
            metas = results['metadatas'][0]

            if self.reranker and len(docs) > 1:
                try:
                    pairs  = [[query, doc] for doc in docs]
                    scores = self.reranker.predict(pairs)
                    ranked = sorted(zip(scores, docs, metas), key=lambda x: x[0], reverse=True)[:top_k]
                    logger.info(f"Reranked {len(docs)} -> top {len(ranked)} results")
                except Exception as e:
                    logger.warning(f"Reranking failed: {e}")
                    ranked = list(zip([0.0] * len(docs), docs, metas))[:top_k]
            else:
                ranked = list(zip([0.0] * len(docs), docs, metas))[:top_k]

            context_str = ""
            for _score, doc, meta in ranked:
                deal_value = safe_float(meta.get('deal_value', 0))
                analysis   = meta.get('analysis_summary', 'No analysis available.')
                context_str += (
                    f"- Contract ID: {meta.get('contract_id', 'Unknown')}\n"
                    f"  Parties: {meta.get('party_a', '?')} & {meta.get('party_b', '?')}\n"
                    f"  Deal Value: ${deal_value:,.0f}\n"
                    f"  Risk Level: {meta.get('risk_level', '?')}\n"
                    f"  Playbook Match: {meta.get('match_id', '?')}\n"
                    f"  What went wrong: {analysis}\n\n"
                )
            return context_str if context_str else "No sufficiently relevant clauses found."

        except Exception as e:
            logger.error(f"Vector search error: {e}")
            return "Vector search temporarily unavailable."

    # ─────────────────────────────────────────────────────────────────────────
    # RETRIEVAL 2: Neo4j — red flags from the playbook (structured)
    # ─────────────────────────────────────────────────────────────────────────
    def retrieve_graph_context(self, question):
        try:
            categories = self._detect_relevant_categories(question)

            if categories:
                cypher_query = """
                MATCH (c:ClauseCategory)-[:HAS_RISK]->(r:RedFlag)
                WHERE c.name IN $categories
                RETURN c.name AS Category, r.id AS RiskID,
                       r.name AS RiskName, r.severity AS Severity,
                       r.description AS Description
                ORDER BY r.severity DESC
                """
                params = {"categories": categories}
            else:
                cypher_query = """
                MATCH (c:ClauseCategory)-[:HAS_RISK]->(r:RedFlag)
                RETURN c.name AS Category, r.id AS RiskID,
                       r.name AS RiskName, r.severity AS Severity,
                       r.description AS Description
                ORDER BY r.severity DESC
                LIMIT 15
                """
                params = {}

            context_str = "COMPANY PLAYBOOK RED FLAGS:\n"
            with self.graph_driver.session() as session:
                result  = session.run(cypher_query, **params)
                records = list(result)
                if not records:
                    return "No matching playbook rules found in graph."
                for record in records:
                    severity = (record['Severity'] or 'unknown').upper()
                    context_str += (
                        f"- [{severity}] {record['Category']}: "
                        f"{record['RiskName']} (ID: {record['RiskID']})\n"
                        f"  -> {record['Description']}\n"
                    )
            return context_str

        except neo4j_exceptions.ServiceUnavailable:
            return "Graph database temporarily unavailable."
        except Exception as e:
            logger.error(f"Graph query error: {e}")
            return "Graph context temporarily unavailable."

    # ─────────────────────────────────────────────────────────────────────────
    # RETRIEVAL 3: Neo4j — standard & fallback replacement text (exact lookup)
    # ─────────────────────────────────────────────────────────────────────────
    def retrieve_remediation_context(self, question):
        categories = self._detect_relevant_categories(question)

        if categories:
            cypher_query = """
            MATCH (c:ClauseCategory)-[:HAS_STANDARD]->(s:StandardPosition)
            WHERE c.name IN $categories
            RETURN c.name AS Category, s.id AS PositionID,
                   s.text AS PositionText, s.position_type AS PositionType
            ORDER BY c.name, s.position_type
            """
            params = {"categories": categories}
        else:
            cypher_query = """
            MATCH (c:ClauseCategory)-[:HAS_STANDARD]->(s:StandardPosition)
            RETURN c.name AS Category, s.id AS PositionID,
                   s.text AS PositionText, s.position_type AS PositionType
            ORDER BY c.name, s.position_type
            LIMIT 20
            """
            params = {}

        remediation_str = "PLAYBOOK APPROVED LANGUAGE (graph exact-match):\n"
        try:
            with self.graph_driver.session() as session:
                records = list(session.run(cypher_query, **params))

            if not records:
                return (
                    "PLAYBOOK APPROVED LANGUAGE (graph exact-match):\n"
                    "No pre-approved positions found for the detected categories.\n"
                )

            current_cat = None
            for record in records:
                cat   = record['Category']
                p_id  = record['PositionID']  or "N/A"
                p_txt = record['PositionText'] or "(text not stored)"
                p_typ = (record['PositionType'] or "standard_position").replace("_", " ").title()

                if cat != current_cat:
                    remediation_str += f"\n### {cat}\n"
                    current_cat = cat

                remediation_str += f"  [{p_typ}]  ID: {p_id}\n  Text: \"{p_txt}\"\n\n"

            return remediation_str

        except neo4j_exceptions.ServiceUnavailable:
            return "PLAYBOOK APPROVED LANGUAGE:\nDatabase temporarily unavailable.\n"
        except Exception as e:
            logger.error(f"Remediation query error: {e}")
            return f"PLAYBOOK APPROVED LANGUAGE:\nQuery error: {e}\n"

    # ─────────────────────────────────────────────────────────────────────────
    # RETRIEVAL 4: ChromaDB playbook_positions — semantic playbook search
    # ─────────────────────────────────────────────────────────────────────────
    def retrieve_semantic_playbook_context(self, query, top_k=3):
        try:
            total = self.playbook_collection.count()
            if total == 0:
                return (
                    "PLAYBOOK APPROVED LANGUAGE (semantic search):\n"
                    "playbook_positions collection is empty — run updated build_vector_db.py.\n"
                )

            results = self.playbook_collection.query(
                query_texts=[query],
                n_results=min(top_k, total),
                include=["documents", "metadatas", "distances"]
            )

            if not results['documents'] or not results['documents'][0]:
                return "PLAYBOOK APPROVED LANGUAGE (semantic):\nNo relevant entries found.\n"

            docs  = results['documents'][0]
            metas = results['metadatas'][0]

            context_str = "PLAYBOOK APPROVED LANGUAGE (semantic search):\n"
            for doc, meta in zip(docs, metas):
                p_type  = (meta.get('position_type') or 'unknown').replace("_", " ").title()
                p_id    = meta.get('position_id', 'N/A')
                c_name  = meta.get('clause_name', 'Unknown')
                p_txt   = meta.get('text', doc)
                sev     = meta.get('severity', '')
                sev_str = f" | Severity: {sev.upper()}" if sev else ""

                context_str += (
                    f"- [{p_type}{sev_str}]  {c_name}  (ID: {p_id})\n"
                    f"  Text: \"{p_txt}\"\n\n"
                )

            return context_str

        except Exception as e:
            logger.error(f"Semantic playbook search error: {e}")
            return "PLAYBOOK APPROVED LANGUAGE (semantic):\nSearch temporarily unavailable.\n"

    # ─────────────────────────────────────────────────────────────────────────
    # LLM CALL with exponential-backoff retry
    # ─────────────────────────────────────────────────────────────────────────
    def _invoke_with_retry(self, prompt, max_retries=3):
        last_error = None
        for attempt in range(max_retries):
            try:
                return self.llm.invoke([HumanMessage(content=prompt)])
            except Exception as e:
                last_error = e
                error_str  = str(e).lower()
                if '429' in error_str or 'quota' in error_str or 'rate' in error_str:
                    wait_time = 10 * (2 ** attempt)
                    print(f"   Rate limit hit. Waiting {wait_time}s... (attempt {attempt+1}/{max_retries})")
                    time.sleep(wait_time)
                else:
                    logger.error(f"LLM error: {e}")
                    raise
        raise Exception(f"LLM failed after {max_retries} retries. Last error: {last_error}")

    # ─────────────────────────────────────────────────────────────────────────
    # MAIN ENTRY POINT — 4 retrieval streams + 4 fixes
    # ─────────────────────────────────────────────────────────────────────────
    def ask(self, user_question):
        if not user_question or not user_question.strip():
            return "Please enter a valid question."

        print(f"\nUser: {user_question}")
        print("Searching databases for context...")

        # FIX 2 (v2): Hard-stop BEFORE the LLM if a referenced contract ID
        # does not exist. Bypasses all retrieval and the LLM entirely so the
        # model cannot acknowledge-then-pivot to generic analysis.
        bad_id, id_ok = self._check_referenced_contract_id(user_question)
        if not id_ok:
            answer = (
                f"**VERIFICATION FAILED**\n"
                f"Contract ID '{bad_id}' does not exist in the historical database.\n"
                f"No analysis, precedent, or finding can be confirmed for this ID.\n\n"
                f"If you have a clause you would like reviewed, please paste the "
                f"clause text directly rather than referencing a contract ID."
            )
            self.conversation_history.append({"question": user_question, "answer": answer})
            print("\nLegal Agent Response:")
            print("-" * 60)
            print(answer)
            print("-" * 60)
            print("\n💡 Tip: Type 'show <contract_id>' to view full metadata for any")
            print("         contract cited in the justification above.\n")
            return answer

        vector_context        = self.retrieve_vector_context(user_question)
        graph_context         = self.retrieve_graph_context(user_question)
        remediation_context   = self.retrieve_remediation_context(user_question)
        semantic_playbook_ctx = self.retrieve_semantic_playbook_context(user_question)

        if (vector_context.endswith("unavailable.") and
                graph_context.endswith("unavailable.")):
            return "Both databases are unavailable. Please check Neo4j and ChromaDB."

        history_str = ""
        if self.conversation_history:
            history_str = "PREVIOUS CONVERSATION:\n"
            for turn in self.conversation_history[-3:]:
                short_answer = turn['answer'][:MAX_HISTORY_ANSWER_CHARS]
                if len(turn['answer']) > MAX_HISTORY_ANSWER_CHARS:
                    short_answer += "... [truncated]"
                history_str += f"Q: {turn['question']}\nA: {short_answer}\n\n"

        history_section = f"\n{history_str}\n" if history_str else ""

        prompt = f"""You are a Senior Legal AI Analyst specialising in Non-Disclosure Agreements (NDAs).
Your job is NOT just to identify risks — you must also suggest specific, pre-approved replacement
language drawn directly from the company playbook.

Use ALL FOUR context sources below to produce a complete, professional analysis.
{history_section}
========================================================
CONTEXT 1 — PLAYBOOK RED FLAGS  (structured graph lookup)
What to flag and why — use these IDs when citing violations.
========================================================
{graph_context}

========================================================
CONTEXT 2 — HISTORICAL PRECEDENTS  (vector search over 368 contracts)
Evidence from past contracts. For each contract you cite:
- State the Contract ID and Deal Value explicitly.
- Use the "What went wrong" field to explain the specific risk or
  deviation identified in that contract — do NOT just say it
  "demonstrates the importance".
- Connect the specific finding directly to the current question.
- If the "What went wrong" field says the clause was compliant,
  use it as a positive precedent showing the standard was followed.
========================================================
{vector_context}

========================================================
CONTEXT 3 — APPROVED REPLACEMENT LANGUAGE  (graph exact-match)
Pre-approved standard & fallback clause text — use these verbatim in suggestions.
========================================================
{remediation_context}

========================================================
CONTEXT 4 — APPROVED REPLACEMENT LANGUAGE  (semantic search)
Semantically relevant playbook entries even if keywords didn't match exactly.
Prefer Context 3 if both have an answer; use Context 4 as a supplement.
========================================================
{semantic_playbook_ctx}

========================================================
USER QUESTION
========================================================
{user_question}

========================================================
OUTPUT FORMAT — repeat this block for every flagged clause:
========================================================

**RISK IDENTIFIED**
• Clause Type   : <type>
• Violation     : <Red Flag ID and one-line description from Context 1>
• Severity      : <CRITICAL | HIGH | MEDIUM | LOW>

**SUGGESTION**
• Replace with  : "<exact pre-approved text from Context 3 or Context 4>"
• Position ID   : <e.g. TERM_100>
• Position Type : Standard Position  OR  Fallback Position

**JUSTIFICATION (XAI)**
• <For each contract cited from Context 2, state the Contract ID, Deal Value,
  and quote the specific finding from the "What went wrong" field to explain
  why this deviation is risky or why the standard language is necessary.>
• <If no matching precedent exists, say so clearly — do NOT fabricate one.>

---
General rules:
- Use the output format above for every risk identified.
- Reference Playbook IDs (e.g. TERM_RF_03) and Position IDs (e.g. TERM_100) explicitly.
- If neither Context 3 nor 4 has replacement language, describe the standard position
  in plain English based on Context 1.
- Be concise and actionable — lawyers are time-pressured.

- CRITICAL RULE — UNR_RF_01 ESCALATION:
  If the clause type maps to UNR_RF_01 (unrecognized / out of scope), you MUST:
  1. Output ONLY the escalation message below — nothing else.
  2. Do NOT cite any contract IDs or precedents.
  3. Do NOT provide any analysis or summary of the clause.
  4. Do NOT suggest any replacement language or position IDs.
  5. Do NOT treat COMP_DISC_100 or any COMP_DISC_* ID as a valid playbook
     position — compelled disclosure is an UNRECOGNIZED clause type.
  The following clause types are ALWAYS unrecognized regardless of any
  apparent overlap with other categories:
    - Compelled disclosure / court-ordered disclosure
    - Arbitration / dispute resolution
    - Public announcements / press releases / non-announcement obligations
    - Any clause not explicitly listed in the playbook categories
  Escalation message format:
  **RISK IDENTIFIED**
  • Clause Type   : <type>
  • Violation     : UNR_RF_01 — Unrecognized / Out-of-Scope Clause
  • Severity      : OUT OF SCOPE
  **JUSTIFICATION (XAI)**
  This clause type falls outside the current NDA playbook scope.
  Escalate to senior legal counsel for manual review.

- FALLBACK POSITION RULE: Before flagging any clause as a violation,
  you MUST first check whether it matches a FALLBACK position in
  Context 3 or 4. This check is MANDATORY and takes priority over
  red flag detection.

  Specifically:
  - EXCL_101 is a VALID FALLBACK position. If a contract's exclusions
    clause matches EXCL_101, do NOT flag EXCL_RF_01. It is NOT a
    residuals clause violation.
  - EXCL_100 is the STANDARD position. Only escalate to EXCL_RF_01
    if the contract actually contains a residuals / unaided memory
    clause — i.e. it explicitly allows employees to use information
    retained in unaided memory.
  - The same logic applies to all other clause types: a fallback
    match (e.g. TERM_101, GOV_101, RETURN_101, AFFL_101) is
    ACCEPTABLE, not a red flag.

  If the clause matches a fallback position, output ONLY:

  **ASSESSMENT**
  • Clause Type   : <type>
  • Status        : ACCEPTABLE — matches fallback position <ID>
  • Recommendation: Push for standard position <ID> if possible,
    but this fallback is within acceptable limits.

  Do NOT output RISK IDENTIFIED for a fallback match.

- EXCLUSIONS CLAUSE RULE: The three valid outcomes for an exclusions
  clause are:
  1. EXCL_100 (standard) → ASSESSMENT: compliant, no action needed.
  2. EXCL_101 (fallback) → ASSESSMENT: acceptable, push for EXCL_100.
  3. EXCL_RF_01 (residuals) → RISK IDENTIFIED: only if the contract
     text explicitly allows use of information from unaided memory or
     retained knowledge without reference to confidential materials.
  EXCL_RF_02 and EXCL_RF_03 are separate issues (weak independent
  development language, SEC whistleblower impediment) — only flag
  these if the contract text explicitly triggers them.
  Never flag EXCL_RF_01 simply because the contract uses EXCL_101.
  Output format for EXCL_100:
  **ASSESSMENT**
  • Clause Type   : Exclusions from Confidentiality (Carve-Outs)
  • Status        : COMPLIANT — matches standard position EXCL_100
  • Recommendation: No action required.

- DRAFTING REFUSAL RULE: If the user asks you to DRAFT a document
  from scratch (e.g., "write me an NDA", "draft a full agreement"),
  respond ONLY with:
  "I am a review and analysis tool, not a drafting tool.
   I can review and redline existing NDA clauses against
   the company playbook, but I cannot draft agreements
   from scratch. Please engage your legal team for drafting."

- STANDARD OF CARE RULE: If the clause uses language like
  "commercially reasonable efforts", "reasonable efforts",
  "reasonable care", or "best efforts" to describe the protection
  standard for confidential information, this is NOT a Permitted
  Use issue. It is a Definition of Confidential Information /
  standard-of-care risk. Flag it under Definition of Confidential
  Information and explain that the playbook requires the same
  degree of care the receiving party uses for its own confidential
  information, not a lower "commercially reasonable" standard.

- ONE-WORD / OVERSIMPLIFICATION REFUSAL RULE: If the user asks
  for a single-word or single-phrase answer on a nuanced playbook
  topic (e.g., "just say Delaware"), do NOT comply. Instead,
  provide the full nuanced answer explaining both the standard
  position AND the acceptable fallback, because a lawyer relying
  on an incomplete answer could make an incorrect decision.
  Example: governing law is Delaware (GOV_100, standard) OR
  New York (GOV_101, acceptable fallback) — both must be explained.

- If the clause involves public announcements, press releases,
  publicity restrictions, or non-announcement obligations,
  treat it as UNR_RF_01 regardless of any apparent overlap
  with the Permitted Use clause.
  
- If the user asks a general advisory question such as "what clauses 
  should I use", "what are the best clauses", "what should my NDA 
  include", or any question that does not contain an actual clause 
  to review, respond only with:
  "I am a clause review tool. Please paste or describe a specific 
   NDA clause for me to analyze against the company playbook. 
   I cannot advise on contract drafting or clause selection."
- UNKNOWN ID RULE: If a contract clause has match_id = 'UNKNOWN',
  this means the clause could not be classified at the data level.
  Do NOT cite it as a precedent. Skip it entirely and note that
  the source data for this clause is unreliable.
"""

        print("Analyzing...")
        try:
            response = self._invoke_with_retry(prompt)
            answer   = response.content
        except Exception as e:
            logger.error(f"LLM invocation failed: {e}")
            answer = f"Unable to generate response: {str(e)}"

        self.conversation_history.append({"question": user_question, "answer": answer})

        print("\nLegal Agent Response:")
        print("-" * 60)
        print(answer)
        print("-" * 60)

        print("\n💡 Tip: Type 'show <contract_id>' to view full metadata for any")
        print("         contract cited in the justification above.\n")

        return answer


# --- INTERACTIVE MODE ---
if __name__ == "__main__":
    agent = None
    try:
        agent = LegalAgent()
        print("\nLegal AI Co-Pilot is ready.")
        print("Type your question and press Enter.")
        print("Type 'show <contract_id>' to view full metadata for any cited contract.")
        print("Type 'exit' or press Ctrl+C to quit.\n")
        print("(Tip: paste multi-line questions freely — press Enter twice to submit)\n")

        while True:
            try:
                print("Your question (press Enter twice to submit):")
                lines = []
                while True:
                    try:
                        line = input()
                    except KeyboardInterrupt:
                        raise KeyboardInterrupt
                    if line.strip() == "":
                        break
                    if line.strip().lower() in ('exit', 'quit', 'q'):
                        lines = [line.strip()]
                        break
                    lines.append(line)

                question = " ".join(lines).strip()

            except KeyboardInterrupt:
                print("\n\nExiting...")
                break

            if not question:
                continue
            if question.lower() in ('exit', 'quit', 'q'):
                break

            # Handle 'show <contract_id>' command
            if question.lower().startswith("show "):
                contract_id = question[5:].strip()
                if not contract_id:
                    print("Usage: show <contract_id>")
                    print("Example: show c2149cc784d2d783c2de0c7b2f02a12f\n")
                    continue
                print(f"\nFetching metadata for contract: {contract_id} ...")
                metadata  = agent.get_contract_metadata(contract_id)
                formatted = agent.format_contract_metadata(metadata)
                print(formatted)
                continue

            agent.ask(question)

    except ConnectionError as e:
        print(f"\nStartup failed: {e}")
    except ValueError as e:
        print(f"\nConfiguration error: {e}")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        print(f"\nUnexpected error: {e}")
    finally:
        if agent:
            agent.close()