import os
import json
from neo4j import GraphDatabase, basic_auth

# --- CONFIGURATION ---
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_AUTH = basic_auth("neo4j", os.environ.get("NEO4J_PASSWORD", ""))
METADATA_FOLDER = 'data/metadata/train'
PLAYBOOK_PATH = 'data/playbook/playbookv1.3.json'

# Maps metadata clause_type values to playbook ClauseCategory names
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

# Consolidates fragmented out-of-scope clause type strings into canonical
# display names before they enter Neo4j. This prevents dozens of near-duplicate
# nodes (e.g. "Non-Compete", "non_compete", "Non-Competition") from being
# stored as separate unconnected nodes in the graph.
# NOTE: These are all still unrecognized clause types — this only fixes
# the node label, not the playbook classification (which remains UNR_RF_01).
STRING_NORMALIZER = {
    # Non-Compete variations
    "non_compete":                          "Non-Competition",
    "non-compete":                          "Non-Competition",
    "Non-Compete":                          "Non-Competition",
    "non-competition":                      "Non-Competition",
    "Non-Competition Agreement":            "Non-Competition",
    # Non-Solicitation variations
    "non_solicitation":                     "Non-Solicitation",
    "Non-Solicitation / Hire":              "Non-Solicitation",
    "Non-Solicitation (Employees)":         "Non-Solicitation",
    "Non-Solicitation (Customers)":         "Non-Solicitation",
    "Standstill and Non-Solicitation":      "Non-Solicitation",
    "non-solicitation":                     "Non-Solicitation",
    # Attorneys' Fees variations
    "Attorney Fees":                        "Attorneys' Fees",
    "Fee Shifting":                         "Attorneys' Fees",
    "Remedies / Fees":                      "Attorneys' Fees",
    "attorneys fees":                       "Attorneys' Fees",
    # Export Controls variations
    "Export Control":                       "Export Controls",
    "export_control":                       "Export Controls",
    "export control":                       "Export Controls",
    # Severance variations
    "severance_condition":                  "Severance",
    "Severance / Change in Control":        "Severance",
    "Severance/Employment Terms":           "Severance",
    # Employment Terms variations
    "at_will_employment":                   "Employment Terms",
    "at-will employment":                   "Employment Terms",
    # Tax variations
    "tax_compliance":                       "Tax Compliance",
    "Tax Compliance Agreement":             "Tax Compliance",
    # Indemnification variations
    "indemnification":                      "Indemnification",
    "Indemnity":                            "Indemnification",
    # IP Assignment variations
    "ip_assignment":                        "IP Assignment",
    "IP Ownership":                         "IP Assignment",
    "Intellectual Property Assignment":     "IP Assignment",
    # Arbitration / Dispute Resolution variations
    "arbitration":                          "Dispute Resolution",
    "Arbitration":                          "Dispute Resolution",
    "dispute_resolution":                   "Dispute Resolution",
    "Mediation":                            "Dispute Resolution",
    # Non-Disparagement variations
    "non_disparagement":                    "Non-Disparagement",
    "Non-Disparagement Agreement":          "Non-Disparagement",
    # Standstill variations
    "standstill":                           "Standstill",
    "Standstill Agreement":                 "Standstill",
    # Boilerplate / Misc — consolidate to Standard Boilerplate
    "Boilerplate":                          "Standard Boilerplate",
    "boilerplate":                          "Standard Boilerplate",
    "Miscellaneous":                        "Standard Boilerplate",
    "miscellaneous":                        "Standard Boilerplate",
}

ID_CORRECTIONS = {
    # --- Batch 1 ---
    'NON_SOL_100':        'UNR_RF_01',
    'STND_100':           'UNR_RF_01',
    'REMEDY_100':         'UNR_RF_01',
    'TERM_SURV_101':      'UNR_RF_01',
    'TERM_SURV_102':      'UNR_RF_01',
    'CI_DEF_RF_01':       'CI_RF_01',
    'CI_DEF_102':         'CI_DEF_101',
    'CI_MARK_101':        'CI_RF_01',
    'INDEM_100':          'UNR_RF_01',
    'DISC_100':           'UNR_RF_01',
    'DISC_REQ_100':       'UNR_RF_01',
    'NON_COMP_RE_01':     'UNR_RF_01',
    'NON_COMP_101':       'UNR_RF_01',
    'RESID_101':          'EXCL_RF_01',
    'SEC_LAW_100':        'UNR_RF_01',
    'INSIDER_101':        'UNR_RF_01',
    'INSIDER_100':        'UNR_RF_01',
    'REGFD_100':          'UNR_RF_01',
    'PURP_100':           'USE_100',
    'COMM_101':           'UNR_RF_01',
    'CLEAN_702':          'UNR_RF_01',
    'REM_100':            'UNR_RF_01',
    'IND_702':            'UNR_RF_01',
    'CONTACT_RESTR_101':  'UNR_RF_01',
    # --- Batch 2 ---
    'ASSIGN_100':         'UNR_RF_01',
    'ARB_100':            'UNR_RF_01',
    'ARB_101':            'UNR_RF_01',
    'CNFL_WAV_01':        'UNR_RF_01',
    'NC_01':              'UNR_RF_01',
    'COMP_101':           'UNR_RF_01',
    'REV_ENG_101':        'UNR_RF_01',
    'REV_ENG_100':        'UNR_RF_01',
    'VOTE_101':           'UNR_RF_01',
    'EMP_LIAB_100':       'UNR_RF_01',
    'REL_NDA_101':        'UNR_RF_01',
    'FIN_RESTR_101':      'UNR_RF_01',
    'LEGAL_101':          'UNR_RF_01',
    'FEE_SHIFT_101':      'UNR_RF_01',
    'FEE_SHIFT_100':      'UNR_RF_01',
    'USE_REST_101':       'UNR_RF_01',
    'ITAR_EAR_100':       'UNR_RF_01',
    'ITAR_100':           'UNR_RF_01',
    'LIMIT_LIAB_101':     'UNR_RF_01',
    'PROXY_STND_100':     'UNR_RF_01',
    'DISPARAGE_100':      'UNR_RF_01',
    'EMP_DISC_100':       'UNR_RF_01',
    'SK_REP_100':         'UNR_RF_01',
    'CTP_101':            'UNR_RF_01',
    'CIV_100':            'UNR_RF_01',
    'PW_MGMT_100':        'UNR_RF_01',
    'CLIENT_NON_SOL_101': 'UNR_RF_01',
    'OWN_CHANGE_100':     'UNR_RF_01',
    'TRADE_REST_101':     'UNR_RF_01',
    # --- Batch 3 ---
    'COMP_DISC_100':      'UNR_RF_01',
    'GOV_RF_00':          'GOV_RF_01',
    'DEF_101':            'CI_DEF_101',
    'DEF_102':            'CI_DEF_101',
    'CARE_101':           'UNR_RF_01',
    'RET_100':            'RETURN_100',
    'RET_101':            'RETURN_101',
    'RET_102':            'RETURN_101',
    'IP_100':             'UNR_RF_01',
    'IP_101':             'UNR_RF_01',
    'IP_102':             'UNR_RF_01',
    'IP_103':             'UNR_RF_01',
    'IP_104':             'UNR_RF_01',
    'IP_201':             'UNR_RF_01',
    'IP_202':             'UNR_RF_01',
    'IP_203':             'UNR_RF_01',
    'IP_204':             'UNR_RF_01',
    'IP_205':             'UNR_RF_01',
    'IP_206':             'UNR_RF_01',
    'IP_207':             'UNR_RF_01',
    'REM_101':            'UNR_RF_01',
    'REM_102':            'UNR_RF_01',
    'REM_103':            'UNR_RF_01',
    'REM_104':            'UNR_RF_01',
    'REM_201':            'UNR_RF_01',
    'REM_205':            'UNR_RF_01',
    'USE_102':            'USE_101',
    'USE_103':            'UNR_RF_01',
    'USE_104':            'UNR_RF_01',
    'DISP_101':           'UNR_RF_01',
    'DISP_102':           'UNR_RF_01',
    'IPR_101':            'UNR_RF_01',
    'BOIL_101':           'UNR_RF_01',
    'MISC_101':           'UNR_RF_01',
    'MISC_102':           'UNR_RF_01',
    'MISC_103':           'UNR_RF_01',
    'MISC_104':           'UNR_RF_01',
    'MISC_105':           'UNR_RF_01',
    'MISC_106':           'UNR_RF_01',
    'NON_101':            'UNR_RF_01',
    'NON_102':            'UNR_RF_01',
    'NON_103':            'UNR_RF_01',
    'NON_104':            'UNR_RF_01',
    'NON_105':            'UNR_RF_01',
    'NON_106':            'UNR_RF_01',
    'NON_110':            'UNR_RF_01',
    'NON_201':            'UNR_RF_01',
    'REL_101':            'UNR_RF_01',
    'REG_101':            'UNR_RF_01',
    'TXN_100':            'UNR_RF_01',
    'TXN_101':            'UNR_RF_01',
    'TXN_102':            'UNR_RF_01',
    'TXN_103':            'UNR_RF_01',
    'TXN_110':            'UNR_RF_01',
    'TXN_201':            'UNR_RF_01',
    'TXN_202':            'UNR_RF_01',
    'TXN_204':            'UNR_RF_01',
    'TXN_205':            'UNR_RF_01',
    'CONF_101':           'CI_DEF_100',
    'CONF_102':           'CI_DEF_101',
    'CONF_103':           'UNR_RF_01',
    'CONF_104':           'UNR_RF_01',
    'CONF_105':           'UNR_RF_01',
    'CONF_106':           'UNR_RF_01',
    'CONF_107':           'UNR_RF_01',
    'CONF_108':           'UNR_RF_01',
    'CONF_109':           'UNR_RF_01',
    'CONF_201':           'UNR_RF_01',
    'CONF_202':           'UNR_RF_01',
    'CONF_203':           'UNR_RF_01',
    'CONF_205':           'UNR_RF_01',
    'EMP_101':            'UNR_RF_01',
    'EMP_102':            'UNR_RF_01',
    'EMP_103':            'UNR_RF_01',
    'EMP_104':            'UNR_RF_01',
    'EXC_101':            'EXCL_101',
    'TECH_101':           'UNR_RF_01',
    'TECH_102':           'UNR_RF_01',
    'LIA_101':            'UNR_RF_01',
    'REP_101':            'UNR_RF_01',
    'PROC_101':           'UNR_RF_01',
    'PROC_102':           'UNR_RF_01',
    'PRIV_101':           'UNR_RF_01',
    'SEC_101':            'UNR_RF_01',
    'STAND_101':          'UNR_RF_01',
    'STAT_101':           'UNR_RF_01',
    'TERM_102':           'TERM_101',
    'NC_101':             'UNR_RF_01',
    'NC_103':             'UNR_RF_01',
    'NC_201':             'UNR_RF_01',
    'NC_202':             'UNR_RF_01',
    'COMP_102':           'UNR_RF_01',
    'COMP_103':           'UNR_RF_01',
    'COMP_202':           'UNR_RF_01',
    'COMP_203':           'UNR_RF_01',
    'COMP_301':           'UNR_RF_01',
    'M&A_201':            'UNR_RF_01',
    'DIS_101':            'UNR_RF_01',
    'DIS_102':            'UNR_RF_01',
    'CI_100':             'CI_DEF_100',
    # --- Teammate fixes ---
    'AFF_101':            'AFFL_101',
    'AFF_RF_01':          'AFFL_RF_01',
    'UN_RF_01':           'UNR_RF_01',
    'RES_RF_01':          'EXCL_RF_01',
    'NC_RF_01':           'UNR_RF_01',
    'NS_100':             'UNR_RF_01',
    'SEV_RF_01':          'UNR_RF_01',
    'AW_100':             'UNR_RF_01',
    'N/A':                'UNKNOWN',
}

# All valid playbook IDs
VALID_PLAYBOOK_IDS = {
    'CI_DEF_100', 'CI_DEF_101',
    'TERM_100', 'TERM_101',
    'GOV_100', 'GOV_101',
    'RETURN_100', 'RETURN_101',
    'EXCL_100', 'EXCL_101',
    'USE_100', 'USE_101',
    'AFFL_100', 'AFFL_101',
    'CI_RF_01', 'CI_RF_02', 'CI_RF_03',
    'TERM_RF_01', 'TERM_RF_02', 'TERM_RF_03',
    'GOV_RF_01', 'GOV_RF_02', 'GOV_RF_03',
    'RETURN_RF_01', 'RETURN_RF_02', 'RETURN_RF_03',
    'EXCL_RF_01', 'EXCL_RF_02', 'EXCL_RF_03',
    'USE_RF_01', 'USE_RF_02',
    'AFFL_RF_01',
    'UNR_RF_01',
    'UNKNOWN',
}


def correct_match_id(match_id):
    if not match_id:
        return 'UNKNOWN'
    corrected = ID_CORRECTIONS.get(match_id, match_id)
    if corrected not in VALID_PLAYBOOK_IDS:
        print(f"   ⚠️  Unknown ID '{match_id}' → UNKNOWN")
        return 'UNKNOWN'
    return corrected


def normalize_clause_type(raw_type: str) -> str:
    """
    Two-step normalization for clause type strings:
    1. Check TYPE_MAPPER first (core playbook types take priority).
    2. If not found, check STRING_NORMALIZER to consolidate
       fragmented out-of-scope label variants into canonical names.
    3. If still not found, return the raw string as-is.
    NOTE: No .title() fallback — it corrupts IDs and playbook names.
    """
    mapped = TYPE_MAPPER.get(raw_type.lower().strip())
    if mapped:
        return mapped
    normalized = STRING_NORMALIZER.get(raw_type.strip())
    if normalized:
        return normalized
    return raw_type.strip()


class KnowledgeGraphBuilder:
    def __init__(self, uri, auth):
        self.driver = GraphDatabase.driver(uri, auth=auth)

    def close(self):
        self.driver.close()

    def clear_database(self):
        print("Clearing existing database...")
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
        print("   Database cleared.")

    def ingest_playbook(self, playbook_path):
        if not os.path.exists(playbook_path):
            print(f"Error: Could not find playbook at {playbook_path}")
            return

        print("Ingesting Playbook Rules...")
        with open(playbook_path, 'r') as f:
            playbook = json.load(f)

        with self.driver.session() as session:
            for clause in playbook['clauses']:
                session.run("""
                    MERGE (c:ClauseCategory {name: $name})
                    SET c.type = $type, c.description = $desc
                """,
                name=clause['clause_name'],
                type=clause['metadata']['clause_type'],
                desc=clause['metadata']['summary'])

                for pos_key in ['standard_position', 'fallback_position']:
                    pos = clause.get(pos_key)
                    if pos and pos.get('id') and pos['id'] != 'N/A':
                        session.run("""
                            MATCH (c:ClauseCategory {name: $cat_name})
                            MERGE (s:StandardPosition {id: $id})
                            SET s.text = $text, s.position_type = $pos_type
                            MERGE (c)-[:HAS_STANDARD]->(s)
                        """,
                        cat_name=clause['clause_name'],
                        id=pos['id'],
                        text=pos['text'],
                        pos_type=pos_key)

                if 'red_flags' in clause:
                    for rf in clause['red_flags']:
                        session.run("""
                            MATCH (c:ClauseCategory {name: $cat_name})
                            MERGE (r:RedFlag {id: $id})
                            SET r.name = $name, r.severity = $severity, r.description = $desc
                            MERGE (c)-[:HAS_RISK]->(r)
                        """,
                        cat_name=clause['clause_name'],
                        id=rf['id'],
                        name=rf['name'],
                        severity=rf['severity'],
                        desc=rf['description'])

        print("   Playbook ingested.")

    def ingest_contracts(self, metadata_folder):
        print("Ingesting Contracts...")

        if not os.path.exists(metadata_folder):
            print(f"Error: Could not find metadata folder at {metadata_folder}")
            return

        files = [f for f in os.listdir(metadata_folder) if f.endswith('.json')]
        total = len(files)
        print(f"   Found {total} metadata files")

        count = 0
        corrected_count = 0
        normalized_count = 0

        with self.driver.session() as session:
            for filename in sorted(files):
                filepath = os.path.join(metadata_folder, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                contract_id = data.get('contract_id', filename.replace('.json', ''))
                session.run(
                """
                MERGE (c:Contract {id: $id})
                    SET c.party_a    = $party_a,
                        c.party_b    = $party_b,
                        c.date       = $date,
                        c.deal_value = $value,
                        c.outcome    = $outcome,
                        c.filename   = $filename
                """,
                id=contract_id,
                party_a=data.get('basic_info', {}).get('party_a', 'Unknown'),
                party_b=data.get('basic_info', {}).get('party_b', 'Unknown'),
                date=data.get('basic_info', {}).get('effective_date', 'Unknown'),
                value=data.get('synthetic_business_context', {}).get('deal_value_usd', 0),
                outcome=data.get('synthetic_business_context', {}).get('outcome_summary', ''),
                filename=data.get('filename', filename))

                for idx, mapping in enumerate(data.get('clause_mapping', [])):

                    raw_risk = str(mapping.get('risk_level', 'unknown')).upper().strip()
                    if 'CRITICAL' in raw_risk:    clean_risk = 'CRITICAL'
                    elif 'HIGH' in raw_risk:      clean_risk = 'HIGH'
                    elif 'MEDIUM' in raw_risk:    clean_risk = 'MEDIUM'
                    elif 'LOW' in raw_risk:       clean_risk = 'LOW'
                    else:                          clean_risk = 'UNKNOWN'

                    # Use the two-step normalizer instead of raw TYPE_MAPPER lookup
                    raw_type = str(mapping.get('clause_type', 'Unknown')).strip()
                    clean_type = normalize_clause_type(raw_type)
                    # Only count STRING_NORMALIZER fixes (fragmented out-of-scope
                    # strings), not standard TYPE_MAPPER renames — otherwise the
                    # counter inflates on every core playbook clause.
                    if raw_type.lower() not in TYPE_MAPPER and clean_type != raw_type:
                        normalized_count += 1

                    raw_notes = mapping.get('analysis_summary', '')
                    if not raw_notes:
                        if clean_risk == 'CRITICAL':
                            raw_notes = "CRITICAL DEVIATION: Immediate manual review required."
                        elif mapping.get('playbook_match_id') in ['UNR_RF_01', 'UNKNOWN']:
                            raw_notes = "UNRECOGNIZED/OUT OF SCOPE: Requires manual review."
                        else:
                            raw_notes = "Standard clause detected."

                    raw_match_id = mapping.get('playbook_match_id', 'UNKNOWN')
                    match_id = correct_match_id(raw_match_id)
                    if match_id != raw_match_id:
                        corrected_count += 1

                    clause_node_id = f"{contract_id}::{clean_type}::{idx}"
                    session.run("""
                        MATCH (cnt:Contract {id: $contract_id})
                        MERGE (cl:ContractClause {clause_node_id: $clause_node_id})
                        SET cl.type        = $type,
                            cl.risk_level  = $risk,
                            cl.analysis    = $notes,
                            cl.match_id    = $match_id,
                            cl.contract_id = $contract_id
                        MERGE (cnt)-[:CONTAINS_CLAUSE]->(cl)
                    """,
                    contract_id=contract_id,
                    clause_node_id=clause_node_id,
                    type=clean_type,
                    risk=clean_risk,
                    notes=raw_notes,
                    match_id=match_id)

                    if match_id and match_id not in ('UNKNOWN', ''):
                        session.run("""
                            MATCH (cl:ContractClause {clause_node_id: $clause_node_id})
                            MATCH (p:StandardPosition {id: $match_id})
                            MERGE (cl)-[:MATCHES_STANDARD]->(p)
                        """,
                        clause_node_id=clause_node_id,
                        match_id=match_id)

                        session.run("""
                            MATCH (cl:ContractClause {clause_node_id: $clause_node_id})
                            MATCH (r:RedFlag {id: $match_id})
                            MERGE (cl)-[:TRIGGERS_RISK]->(r)
                        """,
                        clause_node_id=clause_node_id,
                        match_id=match_id)

                count += 1
                if count % 10 == 0:
                    print(f"   Processed {count}/{total} contracts...")

        print(f"   Finished! Total contracts processed: {count}")
        print(f"   Auto-corrected {corrected_count} hallucinated IDs")
        print(f"   Normalized {normalized_count} fragmented clause type strings")


if __name__ == "__main__":
    print("Starting Knowledge Graph Build...")
    try:
        kg = KnowledgeGraphBuilder(NEO4J_URI, NEO4J_AUTH)
        kg.clear_database()
        kg.ingest_playbook(PLAYBOOK_PATH)
        kg.ingest_contracts(METADATA_FOLDER)
        kg.close()
        print("Knowledge Graph Built Successfully!")
    except Exception as e:
        print(f"Error: {e}")
        raise