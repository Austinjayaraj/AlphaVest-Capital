import sqlite3
import json
import time
from typing import List, Dict, Any, Optional
from config.settings import DB_PATH
from models.schemas import InvestorProfile

class LongTermMemoryManager:
    """
    Manages the long-term relational storage in SQLite for:
    - Investor Profile preferences
    - Short-term & Long-term Chat History
    - Generated reports metadata
    """
    def __init__(self):
        self.db_path = str(DB_PATH)
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """Initializes tables if they do not exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Investor Profile table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS investor_profile (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT,
                    risk_profile TEXT,
                    preferred_industries TEXT,
                    investment_style TEXT,
                    investment_horizon TEXT,
                    frequently_researched TEXT,
                    custom_preferences TEXT,
                    updated_at REAL
                )
            """)
            
            # Chat history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    role TEXT,
                    message TEXT,
                    timestamp REAL
                )
            """)
            
            # Generated reports metadata table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS generated_reports (
                    id TEXT PRIMARY KEY,
                    company TEXT,
                    filename TEXT,
                    report_type TEXT,
                    user_name TEXT,
                    created_at REAL
                )
            """)
            
            # Seed standard investor profile if empty
            cursor.execute("SELECT COUNT(*) FROM investor_profile")
            if cursor.fetchone()[0] == 0:
                cursor.execute("""
                    INSERT INTO investor_profile (
                        name, risk_profile, preferred_industries, investment_style, 
                        investment_horizon, frequently_researched, custom_preferences, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    "AlphaVest Investor",
                    "Medium",
                    json.dumps(["Technology", "Healthcare"]),
                    "Growth",
                    "5-10 years",
                    json.dumps([]),
                    "Prefers high-growth companies with moderate valuation metrics.",
                    time.time()
                ))
            conn.commit()

    # --- Investor Profile Settings Operations ---

    def get_investor_profile(self) -> InvestorProfile:
        """Fetches the singular investor profile stored in the DB."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM investor_profile ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            if row:
                try:
                    pref_ind = json.loads(row["preferred_industries"])
                except Exception:
                    pref_ind = ["Technology"]
                try:
                    freq_res = json.loads(row["frequently_researched"])
                except Exception:
                    freq_res = []
                    
                return InvestorProfile(
                    name=row["name"],
                    risk_profile=row["risk_profile"],
                    preferred_industries=pref_ind,
                    investment_style=row["investment_style"],
                    investment_horizon=row["investment_horizon"],
                    frequently_researched=freq_res,
                    custom_preferences=row["custom_preferences"]
                )
        return InvestorProfile()

    def save_investor_profile(self, profile: InvestorProfile):
        """Updates the singular investor profile."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # Since we only keep one active profile, we update the last row or insert
            cursor.execute("SELECT id FROM investor_profile ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            
            industries_json = json.dumps(profile.preferred_industries)
            researched_json = json.dumps(profile.frequently_researched)
            
            if row:
                cursor.execute("""
                    UPDATE investor_profile
                    SET name = ?, risk_profile = ?, preferred_industries = ?, 
                        investment_style = ?, investment_horizon = ?, 
                        frequently_researched = ?, custom_preferences = ?, updated_at = ?
                    WHERE id = ?
                """, (
                    profile.name, profile.risk_profile, industries_json,
                    profile.investment_style, profile.investment_horizon,
                    researched_json, profile.custom_preferences, time.time(), row["id"]
                ))
            else:
                cursor.execute("""
                    INSERT INTO investor_profile (
                        name, risk_profile, preferred_industries, investment_style,
                        investment_horizon, frequently_researched, custom_preferences, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    profile.name, profile.risk_profile, industries_json,
                    profile.investment_style, profile.investment_horizon,
                    researched_json, profile.custom_preferences, time.time()
                ))
            conn.commit()

    def add_frequently_researched_company(self, company_name: str):
        """Appends a company name to the investor's recently researched list."""
        profile = self.get_investor_profile()
        if company_name not in profile.frequently_researched:
            profile.frequently_researched.append(company_name)
            # Limit list size to top 10
            profile.frequently_researched = profile.frequently_researched[-10:]
            self.save_investor_profile(profile)

    # --- Chat History Operations ---

    def add_chat_message(self, session_id: str, role: str, message: str):
        """Saves a conversation message in chat history."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO chat_history (session_id, role, message, timestamp)
                VALUES (?, ?, ?, ?)
            """, (session_id, role, message, time.time()))
            conn.commit()

    def get_chat_history(self, session_id: str) -> List[Dict[str, str]]:
        """Retrieves history for the session sorted chronologically."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT role, message FROM chat_history 
                WHERE session_id = ? 
                ORDER BY timestamp ASC
            """, (session_id,))
            rows = cursor.fetchall()
            return [{"role": row["role"], "message": row["message"]} for row in rows]

    def clear_chat_history(self, session_id: str):
        """Deletes history messages for a specific session."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM chat_history WHERE session_id = ?", (session_id,))
            conn.commit()

    def get_sessions(self) -> List[str]:
        """Gets all distinct session_ids."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT session_id FROM chat_history ORDER BY timestamp DESC")
            return [row["session_id"] for row in cursor.fetchall() if row["session_id"]]

    # --- Generated Reports Metadata Operations ---

    def add_report_metadata(self, report_id: str, company: str, filename: str, report_type: str, user_name: str = "Standard Client"):
        """Saves generated report record metadata."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO generated_reports (id, company, filename, report_type, user_name, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (report_id, company, filename, report_type, user_name, time.time()))
            conn.commit()

    def get_reports_metadata(self) -> List[Dict[str, Any]]:
        """Retrieves list of all saved reports."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM generated_reports ORDER BY created_at DESC")
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    def delete_report_metadata(self, report_id: str):
        """Deletes a report record from metadata."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM generated_reports WHERE id = ?", (report_id,))
            conn.commit()
