# PrepPilot Manual E2E Verification Checklist

- [ ] Signup with new account → lands on Dashboard with 10 streak XP and 3 Daily Missions.
- [ ] Update Student Profile (College, Target Role, Target Companies, Tamil bio) → persists after reload.
- [ ] Upload non-PDF file → rejected cleanly with 400 error.
- [ ] Upload valid resume PDF → shows extracted text, detected skills, ATS chart, and +50 XP.
- [ ] Ask Resume RAG question in Resume Lab → grounded response returned.
- [ ] Match resume against seeded Zoho JD → match score, matched/missing skills, Career Agent advice.
- [ ] Generate Personalized Roadmap → update 1 module to Completed → +35 XP awarded.
- [ ] Generate Resume MCQ Quiz → submit answers → explanations & confetti shown.
- [ ] Start Adaptive Aptitude Test → verify timer ticks down, difficulty adjusts, finish saves score.
- [ ] Open Company Prep → filter rounds & run AI Prepare Pack.
- [ ] Run AI Mock Interview (Text + Voice) → complete & verify radar evaluation chart.
- [ ] Test Tamil + English AI Chatbot → reply renders clean Tamil script & voice playback works.
- [ ] Open Missions & Badges → verify unlocked badges & XP history.
- [ ] Open Leaderboard → verify ranking order & current student highlight.
- [ ] Add/Move/Delete job application in Kanban Job Tracker.
- [ ] Open Analytics → verify all 4 Recharts panels update live.
