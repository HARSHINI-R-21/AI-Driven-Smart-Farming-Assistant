
"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { onAuthStateChanged, getIdTokenResult, signOut } from "firebase/auth";
import { auth } from "@/lib/firebase";

const API_URL = process.env.NEXT_PUBLIC_API_URL;

const styles = {
  page: {
    minHeight: "100vh",
    background: "#f4f7f5",
    padding: "32px 20px",
    color: "#20352a",
    fontFamily: "Arial, sans-serif",
  },
  container: {
    maxWidth: "1200px",
    margin: "0 auto",
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    flexWrap: "wrap",
    gap: "16px",
    marginBottom: "28px",
  },
  button: {
    border: "none",
    borderRadius: "8px",
    padding: "10px 16px",
    cursor: "pointer",
    background: "#237a45",
    color: "#fff",
    fontWeight: "600",
  },
  secondaryButton: {
    border: "1px solid #cbd8ce",
    borderRadius: "8px",
    padding: "10px 16px",
    cursor: "pointer",
    background: "#fff",
    color: "#20352a",
    fontWeight: "600",
  },
  grid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(190px, 1fr))",
    gap: "16px",
    marginBottom: "28px",
  },
  card: {
    background: "#fff",
    border: "1px solid #e1e9e3",
    borderRadius: "12px",
    padding: "20px",
    boxShadow: "0 2px 8px rgba(0,0,0,0.04)",
    minWidth: 0,
  },
  section: {
    background: "#fff",
    border: "1px solid #e1e9e3",
    borderRadius: "12px",
    padding: "20px",
    marginBottom: "22px",
    overflowX: "auto",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    textAlign: "left",
    fontSize: "14px",
  },
  cell: {
    padding: "12px 10px",
    borderBottom: "1px solid #e8eee9",
    verticalAlign: "top",
  },
};

function StatCard({ title, value }) {
  return (
    <div style={styles.card}>
      <p style={{ color: "#64756a", margin: "0 0 12px" }}>{title}</p>
      <strong style={{ fontSize: "30px", color: "#237a45" }}>
        {value ?? 0}
      </strong>
    </div>
  );
}

function displayDate(value) {
  if (!value) return "Not available";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? "Not available" : date.toLocaleString();
}

export default function AdminPage() {
  const router = useRouter();

  const [authLoading, setAuthLoading] = useState(true);
  const [loading, setLoading] = useState(false);
  const [isAdmin, setIsAdmin] = useState(false);
  const [error, setError] = useState("");
  const [overview, setOverview] = useState(null);
  const [reviews, setReviews] = useState([]);
  const [feedback, setFeedback] = useState([]);
  const [knowledgeBase, setKnowledgeBase] = useState([]);

  const loadAdminData = useCallback(async (user) => {
    setLoading(true);
    setError("");

    try {
      const token = await user.getIdToken();

      const headers = {
        Authorization: `Bearer ${token}`,
      };

      const endpoints = [
        "/admin/overview",
        "/admin/reviews",
        "/admin/feedback",
        "/admin/knowledge-base?limit=50&offset=0",
      ];

      const responses = await Promise.all(
        endpoints.map((endpoint) =>
          fetch(`${API_URL}${endpoint}`, { headers })
        )
      );

      if (responses.some((response) => response.status === 401)) {
        throw new Error("Your login token is invalid or expired. Please sign in again.");
      }

      if (responses.some((response) => response.status === 403)) {
        throw new Error("Administrator access is required to view this page.");
      }

      if (responses.some((response) => !response.ok)) {
        throw new Error("Unable to load admin data. Check that the backend is running.");
      }

      const [overviewData, reviewData, feedbackData, knowledgeData] =
        await Promise.all(responses.map((response) => response.json()));

      setOverview(overviewData);
      setReviews(reviewData.records || []);
      setFeedback(feedbackData.records || []);
      setKnowledgeBase(knowledgeData.records || []);
    } catch (err) {
      setError(err.message || "Something went wrong while loading admin data.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (user) => {
      setAuthLoading(true);
      setError("");
      setIsAdmin(false);

      if (!user) {
        router.replace("/login");
        setAuthLoading(false);
        return;
      }

      try {
        const tokenResult = await getIdTokenResult(user, true);

        if (tokenResult.claims.admin !== true) {
          setError("Administrator access is required to view this page.");
          setAuthLoading(false);
          return;
        }

        setIsAdmin(true);
        await loadAdminData(user);
      } catch (err) {
        setError(err.message || "Unable to verify your administrator access.");
      } finally {
        setAuthLoading(false);
      }
    });

    return () => unsubscribe();
  }, [router, loadAdminData]);

  async function handleLogout() {
    await signOut(auth);
    router.replace("/login");
  }

  if (authLoading) {
    return (
      <main style={styles.page}>
        <p>Verifying administrator access...</p>
      </main>
    );
  }

  return (
    <main style={styles.page}>
      <div style={styles.container}>
        <header style={styles.header}>
          <div>
            <h1 style={{ margin: "0 0 8px", color: "#237a45" }}>
              Smart Farming Assistant
            </h1>
            <h2 style={{ margin: 0 }}>Administrator Dashboard</h2>
            <p style={{ color: "#64756a" }}>
              Monitor response quality, farmer feedback and knowledge-base records.
            </p>
          </div>

          <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
            <button
              style={styles.secondaryButton}
              onClick={() => router.push("/dashboard")}
            >
              Farmer Dashboard
            </button>
            <button style={styles.button} onClick={handleLogout}>
              Sign Out
            </button>
          </div>
        </header>

        {error && (
          <div
            role="alert"
            style={{
              background: "#fff0f0",
              color: "#a32626",
              padding: "14px",
              borderRadius: "8px",
              marginBottom: "20px",
            }}
          >
            {error}
          </div>
        )}

        {isAdmin && (
          <>
            <div style={{ marginBottom: "18px" }}>
              <button
                style={styles.button}
                onClick={() => loadAdminData(auth.currentUser)}
                disabled={loading}
              >
                {loading ? "Refreshing..." : "Refresh Admin Data"}
              </button>
            </div>

            <h2>Overview</h2>

            <div style={styles.grid}>
              <StatCard
                title="Reviewed Responses"
                value={overview?.total_reviewed_responses}
              />
              <StatCard
                title="Flagged Responses"
                value={overview?.flagged_responses}
              />
              <StatCard
                title="No Review Needed"
                value={overview?.responses_without_review_flags}
              />
              <StatCard
                title="Total Feedback"
                value={overview?.total_feedback}
              />
              <StatCard
                title="Helpful Feedback"
                value={overview?.helpful_feedback}
              />
              <StatCard
                title="Not Helpful Feedback"
                value={overview?.not_helpful_feedback}
              />
            </div>

            <section style={styles.section}>
              <h2>Flagged Responses</h2>
              <p style={{ color: "#64756a" }}>
                Responses requiring review based on available retrieval evidence
                and citations. This is not an accuracy score.
              </p>

              {reviews.filter((item) => item.review_status === "needs_review").length === 0 ? (
                <p>No flagged responses found.</p>
              ) : (
                <table style={styles.table}>
                  <thead>
                    <tr>
                      <th style={styles.cell}>Response ID</th>
                      <th style={styles.cell}>Crop</th>
                      <th style={styles.cell}>Reasons</th>
                      <th style={styles.cell}>Language</th>
                      <th style={styles.cell}>Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {reviews
                      .filter((item) => item.review_status === "needs_review")
                      .map((item) => (
                        <tr key={item.response_id}>
                          <td style={styles.cell}>{item.response_id}</td>
                          <td style={styles.cell}>{item.detected_crop || "—"}</td>
                          <td style={styles.cell}>
                            {(item.review_reasons || []).join(", ") || "—"}
                          </td>
                          <td style={styles.cell}>{item.language || "—"}</td>
                          <td style={styles.cell}>{displayDate(item.created_at)}</td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              )}
            </section>

            <section style={styles.section}>
              <h2>Farmer Feedback</h2>

              {feedback.length === 0 ? (
                <p>No feedback records found.</p>
              ) : (
                <table style={styles.table}>
                  <thead>
                    <tr>
                      <th style={styles.cell}>Response ID</th>
                      <th style={styles.cell}>Rating</th>
                      <th style={styles.cell}>Date</th>
                    </tr>
                  </thead>
                  <tbody>
                    {feedback.map((item) => (
                      <tr key={item.response_id}>
                        <td style={styles.cell}>{item.response_id}</td>
                        <td style={styles.cell}>{item.rating || "—"}</td>
                        <td style={styles.cell}>{displayDate(item.created_at)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>

            <section style={styles.section}>
              <h2>Knowledge Base</h2>
              <p style={{ color: "#64756a" }}>
                Read-only view of existing ChromaDB metadata. No knowledge-base
                records are changed by this dashboard.
              </p>

              {knowledgeBase.length === 0 ? (
                <p>No knowledge-base records returned.</p>
              ) : (
                <table style={styles.table}>
                  <thead>
                    <tr>
                      <th style={styles.cell}>Chunk ID</th>
                      <th style={styles.cell}>Crop</th>
                      <th style={styles.cell}>Topic</th>
                      <th style={styles.cell}>Source</th>
                      <th style={styles.cell}>Page</th>
                    </tr>
                  </thead>
                  <tbody>
                    {knowledgeBase.map((item) => (
                      <tr key={item.chunk_id}>
                        <td style={styles.cell}>{item.chunk_id}</td>
                        <td style={styles.cell}>{item.crop || "—"}</td>
                        <td style={styles.cell}>{item.topic || "—"}</td>
                        <td style={styles.cell}>{item.source || "—"}</td>
                        <td style={styles.cell}>{item.source_pdf_page ?? "—"}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </section>
          </>
        )}
      </div>
    </main>
  );
}
