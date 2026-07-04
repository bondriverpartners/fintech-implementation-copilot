from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session
import os
from dotenv import load_dotenv
from openai import OpenAI

app = Flask(__name__)

app.secret_key = "replace-this-later"

# Sample meeting notes used for Demo Mode
# Sample meeting notes used for Demo Mode
DEMO_NOTES = {
    "on-track": """
Weekly implementation status review. Engineering completed API integration testing this week, and the client security review has been completed and approved. User Acceptance Testing is scheduled to begin Monday with all test scripts finalized. The implementation remains on schedule for the June 30 go-live date. No significant risks, blockers, or outstanding dependencies were identified during the meeting. Sarah will facilitate the UAT kickoff meeting on Monday, and Mike will distribute the final deployment checklist before go-live.
""",

    "at-risk": """
Attendees: PMO, Client Operations, Engineering, Vendor Team

Engineering completed ACH payment workflow testing and reported no critical defects.

Client Operations confirmed account onboarding procedures are complete.

The team identified one risk related to delayed SSO configuration from the client's IT department.

Vendor representatives indicated production readiness testing cannot begin until SSO is finalized.

Current go-live date remains July 1, but delays to SSO could impact the schedule.

Action Items:
- Client IT to complete SSO setup by Friday.
- Vendor team to schedule production readiness review.
- PMO to track SSO dependency.
""",

    "delayed": """
Attendees: PMO, Client Operations, Engineering, Vendor Team

The team completed final production-readiness testing for the payments platform this week. During testing, Engineering identified a critical defect in the payment reconciliation process that causes certain transactions to be duplicated under high-volume conditions.

The defect cannot be resolved before the planned July 1 go-live date. The steering committee agreed to postpone go-live by two weeks while Engineering develops and validates a fix.

Client Operations will continue readiness activities, but production deployment cannot proceed until the defect is remediated and regression testing is complete.

Action Items:
- Engineering: Develop and unit-test the reconciliation defect fix by Wednesday.
- Vendor Team: Complete regression testing after the fix is deployed to the test environment.
- PMO: Update the integrated project plan and communicate the revised go-live date to stakeholders.
- Client Operations: Update training and communications plans to reflect the revised go-live date.
"""
}

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=api_key)

print(
    "Flask startup:",
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    "| API key loaded:",
    api_key is not None
)

@app.route("/", methods=["GET", "POST"])
def home():
   
   debug_mode = False

   print(request.method)

   meeting_notes = ""
   
   analysis = ""

   status = ""
   
   if request.method == "POST":

      meeting_notes = request.form["meeting_notes"]

   #  print(meeting_notes)

      print("Meeting notes:", meeting_notes)
      print("Meeting notes length:", len(meeting_notes))

      response = client.responses.create(
         model="gpt-5",
         input=f"""
      You are a fintech implementation analyst.

      Analyze the meeting notes and provide the following sections.

      Overall Status

      Executive Summary
      
      Risks
      
      Blockers
      
      Dependencies
      
      Action Items

      Determine Overall Status using these rules:

      - ON TRACK: No significant risks to timeline or delivery.
      - AT RISK: Risks or dependencies may impact timeline or delivery.
      - DELAYED: A blocker or issue has already caused a schedule delay.

      Format your response exactly as follows:

      Overall Status:
      <ON TRACK, AT RISK, or DELAYED>

      Executive Summary:
      <summary>

      Risks:
      - risk 1
      - risk 2

      Blockers:
      - blocker 1
      - blocker 2

      Dependencies:
      - dependency 1
      - dependency 2

      Action Items:
      - owner: action item 1
      - owner: action item 2

      Do not repeat the project status in the Executive Summary. The Overall Status will be displayed separately by the application.
      
      If a category has no items, write "None identified."
      
      Meeting Notes:

      {meeting_notes}
     """
   )

      analysis = response.output_text

      print("\n=== ANALYSIS ===")
      print(analysis)
      print("=== END ANALYSIS ===\n")

      status = ""

      if "Overall Status:" in analysis:

         status = (
            analysis.split("Overall Status:")[1]
            .strip()
            .split("\n")[0]
            .strip()
         )

         analysis = analysis.replace(
            f"Overall Status:\n{status}\n\n",
            ""
         )

      executive_summary = ""

      if "Executive Summary:" in analysis:

         executive_summary = (
            analysis.split("Executive Summary:")[1]
            .split("Risks:")[0]
            .strip()
         )

      risks = ""

      if "Risks:" in analysis:

         risks = (
            analysis.split("Risks:")[1]
            .split("Blockers:")[0]
            .strip()
         )

      blockers = ""

      if "Blockers:" in analysis:

         blockers = (
            analysis.split("Blockers:")[1]
            .split("Dependencies:")[0]
            .strip()
         )

      dependencies = ""

      if "Dependencies:" in analysis:

         dependencies = (
            analysis.split("Dependencies:")[1]
            .split("Action Items:")[0]
            .strip()
         )

      action_items = ""

      if "Action Items:" in analysis:

         action_items = (
            analysis.split("Action Items:")[1]
            .strip()
         )
     
      print("DEBUG MODE =", debug_mode)

      session["meeting_notes"] = meeting_notes
      session["analysis"] = analysis
      session["status"] = status
      session["executive_summary"] = executive_summary
      session["risks"] = risks
      session["blockers"]= blockers
      session["dependencies"] = dependencies
      session["action_items"] = action_items


      return redirect(url_for("home"))

   meeting_notes = session.get("meeting_notes", "")
   analysis = session.get("analysis", "")
   status = session.get("status", "")
   executive_summary = session.get("executive_summary", "")
   risks = session.get("risks", "")
   blockers = session.get("blockers", "")
   dependencies = session.get("dependencies", "")
   action_items = session.get("action_items", "")

   return render_template(
      "index.html",
      meeting_notes=meeting_notes,
      analysis=analysis,
      status=status,
      executive_summary=executive_summary,
      risks=risks,
      blockers=blockers,
      dependencies=dependencies,
      action_items=action_items,
      debug_mode=debug_mode,
      current_year=datetime.now().year
   )

@app.route("/new-analysis")
def new_analysis():

   session.clear()

   return redirect(url_for("home"))

@app.route("/demo/<scenario>")
def demo(scenario):

   session.clear()

   meeting_notes = DEMO_NOTES[scenario]

   print("\n=== DEMO MEETING NOTES ===")
   print(meeting_notes)
   print("=== END DEMO MEETING NOTES ===\n")

   session["meeting_notes"] = meeting_notes

   return redirect(url_for("home"))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    app.run(host="0.0.0.0", port=port)