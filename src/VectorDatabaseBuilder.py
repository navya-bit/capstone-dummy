import os
import json
import chromadb
from chromadb.utils import embedding_functions

# --- CONFIGURATION ---
METADATA_FOLDER = 'data/metadata/train'
CHROMA_DB_DIR   = '/Users/prekshakreddy/Desktop/capstone_team_33/data/chroma_db'
PLAYBOOK_PATH   = 'data/playbook/playbookv1.3.json'

TYPE_MAPPER = {
    "confidentiality":    "Definition of Confidential Information",
    "duration":           "Term of Confidentiality (Duration)",
    "governing_law":      "Governing Law & Jurisdiction",
    "return_destruction": "Return or Destruction of Information",
    "exclusions":         "Exclusions from Confidentiality (Carve-Outs)",
    "use":                "Permitted Use (Purpose)",
    "affiliates":         "Handling of Affiliates",
    "boilerplate":        "Standard Boilerplate",
    "default_handler":    "Policy: Unrecognized Clauses",
}

STRING_NORMALIZER = {
    "non_compete": "Non-Competition", "non-compete": "Non-Competition",
    "Non-Compete": "Non-Competition", "non-competition": "Non-Competition",
    "Non-Competition Agreement": "Non-Competition",
    "non_solicitation": "Non-Solicitation", "Non-Solicitation / Hire": "Non-Solicitation",
    "Non-Solicitation (Employees)": "Non-Solicitation", "Non-Solicitation (Customers)": "Non-Solicitation",
    "Standstill and Non-Solicitation": "Non-Solicitation", "non-solicitation": "Non-Solicitation",
    "Attorney Fees": "Attorneys' Fees", "Fee Shifting": "Attorneys' Fees",
    "Remedies / Fees": "Attorneys' Fees", "attorneys fees": "Attorneys' Fees",
    "Export Control": "Export Controls", "export_control": "Export Controls", "export control": "Export Controls",
    "severance_condition": "Severance", "Severance / Change in Control": "Severance", "Severance/Employment Terms": "Severance",
    "at_will_employment": "Employment Terms", "at-will employment": "Employment Terms",
    "tax_compliance": "Tax Compliance", "Tax Compliance Agreement": "Tax Compliance",
    "indemnification": "Indemnification", "Indemnity": "Indemnification",
    "ip_assignment": "IP Assignment", "IP Ownership": "IP Assignment", "Intellectual Property Assignment": "IP Assignment",
    "arbitration": "Dispute Resolution", "Arbitration": "Dispute Resolution",
    "dispute_resolution": "Dispute Resolution", "Mediation": "Dispute Resolution",
    "non_disparagement": "Non-Disparagement", "Non-Disparagement Agreement": "Non-Disparagement",
    "standstill": "Standstill", "Standstill Agreement": "Standstill",
    "Boilerplate": "Standard Boilerplate", "boilerplate": "Standard Boilerplate",
    "Miscellaneous": "Standard Boilerplate", "miscellaneous": "Standard Boilerplate",
    "Standstill Agreement": "Standstill",              # ← MISSING
    "Non-Disparagement Agreement": "Non-Disparagement" # ← MISSING
}

ID_CORRECTIONS = {
    'NON_SOL_100': 'UNR_RF_01', 'STND_100': 'UNR_RF_01', 'REMEDY_100': 'UNR_RF_01',
    'TERM_SURV_101': 'UNR_RF_01', 'TERM_SURV_102': 'UNR_RF_01',
    'CI_DEF_RF_01': 'CI_RF_01', 'CI_DEF_102': 'CI_DEF_101', 'CI_MARK_101': 'CI_RF_01',
    'INDEM_100': 'UNR_RF_01', 'DISC_100': 'UNR_RF_01', 'DISC_REQ_100': 'UNR_RF_01',
    'NON_COMP_RE_01': 'UNR_RF_01', 'NON_COMP_101': 'UNR_RF_01', 'RESID_101': 'EXCL_RF_01',
    'SEC_LAW_100': 'UNR_RF_01', 'INSIDER_101': 'UNR_RF_01', 'INSIDER_100': 'UNR_RF_01',
    'REGFD_100': 'UNR_RF_01', 'PURP_100': 'USE_100', 'COMM_101': 'UNR_RF_01',
    'CLEAN_702': 'UNR_RF_01', 'REM_100': 'UNR_RF_01', 'IND_702': 'UNR_RF_01',
    'CONTACT_RESTR_101': 'UNR_RF_01', 'ASSIGN_100': 'UNR_RF_01', 'ARB_100': 'UNR_RF_01',
    'ARB_101': 'UNR_RF_01', 'CNFL_WAV_01': 'UNR_RF_01', 'NC_01': 'UNR_RF_01',
    'COMP_101': 'UNR_RF_01', 'REV_ENG_101': 'UNR_RF_01', 'REV_ENG_100': 'UNR_RF_01',
    'VOTE_101': 'UNR_RF_01', 'EMP_LIAB_100': 'UNR_RF_01', 'REL_NDA_101': 'UNR_RF_01',
    'FIN_RESTR_101': 'UNR_RF_01', 'LEGAL_101': 'UNR_RF_01', 'FEE_SHIFT_101': 'UNR_RF_01',
    'FEE_SHIFT_100': 'UNR_RF_01', 'USE_REST_101': 'UNR_RF_01', 'ITAR_EAR_100': 'UNR_RF_01',
    'ITAR_100': 'UNR_RF_01', 'LIMIT_LIAB_101': 'UNR_RF_01', 'PROXY_STND_100': 'UNR_RF_01',
    'DISPARAGE_100': 'UNR_RF_01', 'EMP_DISC_100': 'UNR_RF_01', 'SK_REP_100': 'UNR_RF_01',
    'CTP_101': 'UNR_RF_01', 'CIV_100': 'UNR_RF_01', 'PW_MGMT_100': 'UNR_RF_01',
    'CLIENT_NON_SOL_101': 'UNR_RF_01', 'OWN_CHANGE_100': 'UNR_RF_01', 'TRADE_REST_101': 'UNR_RF_01',
    'COMP_DISC_100': 'UNR_RF_01', 'GOV_RF_00': 'GOV_RF_01', 'DEF_101': 'CI_DEF_101',
    'DEF_102': 'CI_DEF_101', 'CARE_101': 'UNR_RF_01', 'RET_100': 'RETURN_100',
    'RET_101': 'RETURN_101', 'RET_102': 'RETURN_101', 'IP_100': 'UNR_RF_01',
    'IP_101': 'UNR_RF_01', 'IP_102': 'UNR_RF_01', 'IP_103': 'UNR_RF_01',
    'IP_104': 'UNR_RF_01', 'IP_201': 'UNR_RF_01', 'IP_202': 'UNR_RF_01',
    'IP_203': 'UNR_RF_01', 'IP_204': 'UNR_RF_01', 'IP_205': 'UNR_RF_01',
    'IP_206': 'UNR_RF_01', 'IP_207': 'UNR_RF_01', 'REM_101': 'UNR_RF_01',
    'REM_102': 'UNR_RF_01', 'REM_103': 'UNR_RF_01', 'REM_104': 'UNR_RF_01',
    'REM_201': 'UNR_RF_01', 'REM_205': 'UNR_RF_01', 'USE_102': 'USE_101',
    'USE_103': 'UNR_RF_01', 'USE_104': 'UNR_RF_01', 'DISP_101': 'UNR_RF_01',
    'DISP_102': 'UNR_RF_01', 'IPR_101': 'UNR_RF_01', 'BOIL_101': 'UNR_RF_01',
    'MISC_101': 'UNR_RF_01', 'MISC_102': 'UNR_RF_01', 'MISC_103': 'UNR_RF_01',
    'MISC_104': 'UNR_RF_01', 'MISC_105': 'UNR_RF_01', 'MISC_106': 'UNR_RF_01',
    'NON_101': 'UNR_RF_01', 'NON_102': 'UNR_RF_01', 'NON_103': 'UNR_RF_01',
    'NON_104': 'UNR_RF_01', 'NON_105': 'UNR_RF_01', 'NON_106': 'UNR_RF_01',
    'NON_110': 'UNR_RF_01', 'NON_201': 'UNR_RF_01', 'REL_101': 'UNR_RF_01',
    'REG_101': 'UNR_RF_01', 'TXN_100': 'UNR_RF_01', 'TXN_101': 'UNR_RF_01',
    'TXN_102': 'UNR_RF_01', 'TXN_103': 'UNR_RF_01', 'TXN_110': 'UNR_RF_01',
    'TXN_201': 'UNR_RF_01', 'TXN_202': 'UNR_RF_01', 'TXN_204': 'UNR_RF_01',
    'TXN_205': 'UNR_RF_01', 'CONF_101': 'CI_DEF_100', 'CONF_102': 'CI_DEF_101',
    'CONF_103': 'UNR_RF_01', 'CONF_104': 'UNR_RF_01', 'CONF_105': 'UNR_RF_01',
    'CONF_106': 'UNR_RF_01', 'CONF_107': 'UNR_RF_01', 'CONF_108': 'UNR_RF_01',
    'CONF_109': 'UNR_RF_01', 'CONF_201': 'UNR_RF_01', 'CONF_202': 'UNR_RF_01',
    'CONF_203': 'UNR_RF_01', 'CONF_205': 'UNR_RF_01', 'EMP_101': 'UNR_RF_01',
    'EMP_102': 'UNR_RF_01', 'EMP_103': 'UNR_RF_01', 'EMP_104': 'UNR_RF_01',
    'EXC_101': 'EXCL_101', 'TECH_101': 'UNR_RF_01', 'TECH_102': 'UNR_RF_01',
    'LIA_101': 'UNR_RF_01', 'REP_101': 'UNR_RF_01', 'PROC_101': 'UNR_RF_01',
    'PROC_102': 'UNR_RF_01', 'PRIV_101': 'UNR_RF_01', 'SEC_101': 'UNR_RF_01',
    'STAND_101': 'UNR_RF_01', 'STAT_101': 'UNR_RF_01', 'TERM_102': 'TERM_101',
    'NC_101': 'UNR_RF_01', 'NC_103': 'UNR_RF_01', 'NC_201': 'UNR_RF_01',
    'NC_202': 'UNR_RF_01', 'COMP_102': 'UNR_RF_01', 'COMP_103': 'UNR_RF_01',
    'COMP_202': 'UNR_RF_01', 'COMP_203': 'UNR_RF_01', 'COMP_301': 'UNR_RF_01',
    'M&A_201': 'UNR_RF_01', 'DIS_101': 'UNR_RF_01', 'DIS_102': 'UNR_RF_01',
    'CI_100': 'CI_DEF_100',
}

VALID_PLAYBOOK_IDS = {
    'CI_DEF_100', 'CI_DEF_101', 'TERM_100', 'TERM_101', 'GOV_100', 'GOV_101',
    'RETURN_100', 'RETURN_101', 'EXCL_100', 'EXCL_101', 'USE_100', 'USE_101',
    'AFFL_100', 'AFFL_101', 'CI_RF_01', 'CI_RF_02', 'CI_RF_03',
    'TERM_RF_01', 'TERM_RF_02', 'TERM_RF_03', 'GOV_RF_01', 'GOV_RF_02', 'GOV_RF_03',
    'RETURN_RF_01', 'RETURN_RF_02', 'RETURN_RF_03', 'EXCL_RF_01', 'EXCL_RF_02', 'EXCL_RF_03',
    'USE_RF_01', 'USE_RF_02', 'AFFL_RF_01', 'UNR_RF_01', 'UNKNOWN',
}


def correct_match_id(match_id):
    if not match_id:
        return 'UNKNOWN'
    corrected = ID_CORRECTIONS.get(match_id, match_id)
    if corrected not in VALID_PLAYBOOK_IDS:
        return 'UNKNOWN'
    return corrected

def normalize_clause_type(raw_type: str) -> str:
    mapped = TYPE_MAPPER.get(raw_type.lower().strip())
    if mapped: return mapped
    normalized = STRING_NORMALIZER.get(raw_type.strip())
    if normalized: return normalized
    return raw_type.strip()

def safe_str(value, default='Unknown'):
    if value is None:
        return default
    return str(value).strip() or default


def safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


class VectorDatabaseBuilder:
    def __init__(self, db_path):
        print(f"Connecting to ChromaDB at {db_path}...")
        self.client = chromadb.PersistentClient(path=db_path)
        self.embedding_func = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )

        # ── Collection 1: contract clauses (historical precedents) ─────────────
        try:
            self.client.delete_collection(name="legal_clauses")
            print("Cleared existing 'legal_clauses' collection.")
        except Exception:
            pass
        self.clause_collection = self.client.create_collection(
            name="legal_clauses",
            embedding_function=self.embedding_func
        )

        # ── Collection 2: playbook positions & red flags ────────────────────────
        try:
            self.client.delete_collection(name="playbook_positions")
            print("Cleared existing 'playbook_positions' collection.")
        except Exception:
            pass
        self.playbook_collection = self.client.create_collection(
            name="playbook_positions",
            embedding_function=self.embedding_func
        )

    # ──────────────────────────────────────────────────────────────────────────
    # COLLECTION 1 — embed historical contract clauses
    # ──────────────────────────────────────────────────────────────────────────
    def ingest_contracts_to_vectors(self, metadata_folder):
        print("\nEmbedding contract clauses from metadata/train...")

        if not os.path.exists(metadata_folder):
            print(f"Error: Could not find folder at {metadata_folder}")
            return

        documents, metadatas, ids = [], [], []
        count = corrected_count = normalized_count = 0

        for filename in sorted(os.listdir(metadata_folder)):
            if not filename.endswith('.json'):
                continue

            filepath = os.path.join(metadata_folder, filename)
            with open(filepath, 'r') as f:
                data = json.load(f)

            contract_id    = safe_str(data.get('contract_id', filename.replace('.json', '')))
            party_a        = safe_str(data.get('basic_info', {}).get('party_a'))
            party_b        = safe_str(data.get('basic_info', {}).get('party_b'))
            effective_date = safe_str(data.get('basic_info', {}).get('effective_date'))
            jurisdiction   = safe_str(data.get('basic_info', {}).get('jurisdiction'))
            outcome        = safe_str(data.get('synthetic_business_context', {}).get('outcome_summary'), default='')
            deal_value     = safe_float(data.get('synthetic_business_context', {}).get('deal_value_usd'))

            for idx, mapping in enumerate(data.get('clause_mapping', [])):
                raw_risk = str(mapping.get('risk_level', 'unknown')).upper().strip()
                if   'CRITICAL' in raw_risk: clean_risk = 'CRITICAL'
                elif 'HIGH'     in raw_risk: clean_risk = 'HIGH'
                elif 'MEDIUM'   in raw_risk: clean_risk = 'MEDIUM'
                elif 'LOW'      in raw_risk: clean_risk = 'LOW'
                else:                        clean_risk = 'UNKNOWN'

                raw_type   = str(mapping.get('clause_type', 'Unknown')).strip()
                clean_type = normalize_clause_type(raw_type)
                
                if raw_type.lower() not in TYPE_MAPPER and clean_type != raw_type:
                    normalized_count += 1

                raw_match_id = mapping.get('playbook_match_id', 'UNKNOWN')
                match_id     = correct_match_id(raw_match_id)
                if match_id != raw_match_id:
                    corrected_count += 1

                raw_notes = mapping.get('analysis_summary', '')
                if not raw_notes:
                    if clean_risk == 'CRITICAL':
                        raw_notes = "CRITICAL DEVIATION: Immediate manual review required."
                    elif match_id in ['UNR_RF_01', 'UNKNOWN']:
                        raw_notes = "UNRECOGNIZED: Manual legal review required."
                    else:
                        raw_notes = "Standard clause detected."
                raw_notes = safe_str(raw_notes, default='Standard clause detected.')

                searchable_text = (
                    f"Clause Type: {clean_type}. "
                    f"Playbook Match: {match_id}. "
                    f"Risk Level: {clean_risk}. "
                    f"Analysis: {raw_notes}. "
                    f"Business Outcome: {outcome}"
                )

                meta = {
                    "contract_id":      safe_str(contract_id),
                    "party_a":          safe_str(party_a),
                    "party_b":          safe_str(party_b),
                    "effective_date":   safe_str(effective_date),
                    "jurisdiction":     safe_str(jurisdiction),
                    "clause_type":      safe_str(clean_type),
                    "risk_level":       safe_str(clean_risk),
                    "match_id":         safe_str(match_id),
                    "deal_value":       safe_float(deal_value),
                    "analysis_summary": safe_str(raw_notes),
                }

                documents.append(searchable_text)
                metadatas.append(meta)
                ids.append(f"{contract_id}_clause_{idx}")

            count += 1
            if count % 10 == 0:
                print(f"   Embedded {count} contracts so far...")

        if documents:
            self.clause_collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"\nSUCCESS: Added {len(documents)} contract clauses to 'legal_clauses'.")
            print(f"Auto-corrected {corrected_count} hallucinated IDs.")
            print(f"Normalized {normalized_count} fragmented clause type strings.")
        else:
            print("No documents found to embed.")

    # ──────────────────────────────────────────────────────────────────────────
    # COLLECTION 2 — embed playbook standard positions, fallback positions,
    #                and red flag descriptions
    # ──────────────────────────────────────────────────────────────────────────
    def ingest_playbook_to_vectors(self, playbook_path):
        print("\nEmbedding playbook positions and red flags into 'playbook_positions'...")

        if not os.path.exists(playbook_path):
            print(f"Error: Could not find playbook at {playbook_path}")
            return

        with open(playbook_path, 'r') as f:
            playbook = json.load(f)

        documents, metadatas, ids = [], [], []

        for clause in playbook.get('clauses', []):
            clause_name = clause.get('clause_name', 'Unknown')
            clause_type = clause.get('metadata', {}).get('clause_type', 'unknown')
            summary     = clause.get('metadata', {}).get('summary', '')
            strategy    = clause.get('strategy', '')

            # ── Standard position ───────────────────────────────────────────
            std = clause.get('standard_position', {})
            if std.get('id') and std['id'] != 'N/A' and std.get('text') and std['text'] != 'N/A':
                searchable = (
                    f"Playbook Standard Position for {clause_name}. "
                    f"ID: {std['id']}. "
                    f"Text: {std['text']}. "
                    f"Context: {summary}. "
                    f"Strategy: {strategy}"
                )
                documents.append(searchable)
                metadatas.append({
                    "position_id":   std['id'],
                    "position_type": "standard_position",
                    "clause_name":   clause_name,
                    "clause_type":   clause_type,
                    "text":          std['text'],
                    "summary":       safe_str(summary),
                })
                ids.append(f"playbook_std_{std['id']}")

            # ── Fallback position ────────────────────────────────────────────
            fb = clause.get('fallback_position', {})
            if fb.get('id') and fb['id'] != 'N/A' and fb.get('text') and fb['text'] != 'N/A':
                searchable = (
                    f"Playbook Fallback Position for {clause_name}. "
                    f"ID: {fb['id']}. "
                    f"Text: {fb['text']}. "
                    f"Context: {summary}. "
                    f"Strategy: {strategy}"
                )
                documents.append(searchable)
                metadatas.append({
                    "position_id":   fb['id'],
                    "position_type": "fallback_position",
                    "clause_name":   clause_name,
                    "clause_type":   clause_type,
                    "text":          fb['text'],
                    "summary":       safe_str(summary),
                })
                ids.append(f"playbook_fb_{fb['id']}")

            # ── Red flags ────────────────────────────────────────────────────
            for rf in clause.get('red_flags', []):
                rf_id   = rf.get('id', 'UNKNOWN')
                rf_name = rf.get('name', '')
                rf_desc = rf.get('description', '')
                rf_expl = rf.get('explanation_for_user', '')
                rf_sev  = rf.get('severity', 'unknown')

                searchable = (
                    f"Red Flag in {clause_name}: {rf_name}. "
                    f"Severity: {rf_sev}. "
                    f"Description: {rf_desc}. "
                    f"Explanation: {rf_expl}"
                )
                documents.append(searchable)
                metadatas.append({
                    "position_id":   rf_id,
                    "position_type": "red_flag",
                    "clause_name":   clause_name,
                    "clause_type":   clause_type,
                    "severity":      rf_sev,
                    "text":          rf_desc,
                    "summary":       safe_str(rf_expl or rf_desc),
                })
                ids.append(f"playbook_rf_{rf_id}")

        if documents:
            self.playbook_collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )
            print(f"SUCCESS: Added {len(documents)} playbook entries to 'playbook_positions'.")
            print(f"  Breakdown:")
            std_count = sum(1 for m in metadatas if m['position_type'] == 'standard_position')
            fb_count  = sum(1 for m in metadatas if m['position_type'] == 'fallback_position')
            rf_count  = sum(1 for m in metadatas if m['position_type'] == 'red_flag')
            print(f"    Standard positions : {std_count}")
            print(f"    Fallback positions : {fb_count}")
            print(f"    Red flags          : {rf_count}")
        else:
            print("No playbook entries found to embed.")


# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Starting Vector Database Build...")
    vdb = VectorDatabaseBuilder(CHROMA_DB_DIR)
    vdb.ingest_contracts_to_vectors(METADATA_FOLDER)   # Collection 1
    vdb.ingest_playbook_to_vectors(PLAYBOOK_PATH)       # Collection 2
    print("\nVector database is ready!")