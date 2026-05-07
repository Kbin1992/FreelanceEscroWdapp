# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }

from genlayer import *
import json

STATUS_OPEN        = "open"
STATUS_IN_PROGRESS = "in_progress"
STATUS_SUBMITTED   = "submitted"
STATUS_COMPLETED   = "completed"
STATUS_DISPUTED    = "disputed"

class FreelanceEscrow(gl.Contract):
    client:             Address
    freelancer:         Address
    payment_amount:     u256
    job_title:          str
    job_description:    str
    acceptance_criteria: str
    proof_of_work:      str
    proof_url:          str
    status:             str
    ai_verdict:         str
    ai_reasoning:       str
    last_result:        str

    def __init__(self, job_title: str, job_description: str, acceptance_criteria: str):
        self.client              = gl.message.sender_address
        self.freelancer          = gl.message.sender_address  # placeholder until accepted
        self.payment_amount      = gl.message.value
        self.job_title           = job_title
        self.job_description     = job_description
        self.acceptance_criteria = acceptance_criteria
        self.proof_of_work       = ""
        self.proof_url           = ""
        self.status              = STATUS_OPEN
        self.ai_verdict          = ""
        self.ai_reasoning        = ""
        self.last_result         = ""

    # ─────────────────────────────────────────────────────────────────────────
    # Write Methods
    # ─────────────────────────────────────────────────────────────────────────

    @gl.public.write
    def accept_job(self):
        assert self.status == STATUS_OPEN, "Job is not open for acceptance"
        self.freelancer = gl.message.sender_address
        self.status     = STATUS_IN_PROGRESS

    @gl.public.write
    def submit_work(self, proof: str, proof_url: str):
        assert self.status == STATUS_IN_PROGRESS, "Job is not in progress"
        assert len(proof) > 5, "Provide a valid proof description"
        self.proof_of_work = proof
        self.proof_url     = proof_url
        self.status        = STATUS_SUBMITTED

    @gl.public.write
    def evaluate(self):
        assert self.status == STATUS_SUBMITTED, "Work has not been submitted yet"

        # Build a rich prompt the AI validators will use
        base_prompt = f"""You are a strict and fair freelance work evaluator operating on a blockchain.

Job Title: {self.job_title}
Job Description: {self.job_description}
Acceptance Criteria: {self.acceptance_criteria}
Freelancer's Proof of Work: {self.proof_of_work}

Rules:
- Respond ONLY with valid JSON, nothing else.
- JSON format: {{"verdict": "APPROVED" or "REJECTED", "reason": "one sentence explanation"}}
- APPROVED means the proof clearly meets the acceptance criteria.
- REJECTED means the proof does NOT meet the acceptance criteria.
"""

        def leader_fn():
            # Optionally fetch live evidence if a URL was provided
            evidence = ""
            if self.proof_url:
                try:
                    page = gl.nondet.web.render(self.proof_url, mode="text")
                    evidence = page[:2000]
                except:
                    evidence = "Could not fetch proof URL."

            full_prompt = base_prompt
            if evidence:
                full_prompt += f"\nLive evidence fetched from {self.proof_url}:\n{evidence}"

            return gl.nondet.exec_prompt(full_prompt, response_format="json")

        def validator_fn(leaders_res) -> bool:
            if not isinstance(leaders_res, gl.vm.Return):
                return False
            my_result = leader_fn()
            # Validators agree when the verdict matches
            return my_result.get("verdict") == leaders_res.calldata.get("verdict")

        # Run non-deterministic consensus across 5 AI validators (Bradbury pattern)
        result = gl.vm.run_nondet_unsafe(leader_fn, validator_fn)

        approved = result.get("verdict", "REJECTED") == "APPROVED"
        reason   = result.get("reason", "No reason provided.")

        self.ai_verdict   = "APPROVED" if approved else "REJECTED"
        self.ai_reasoning = reason

        if approved:
            self.status = STATUS_COMPLETED
            gl.transfer(self.freelancer, self.payment_amount)
        else:
            self.status = STATUS_DISPUTED
            gl.transfer(self.client, self.payment_amount)

        self.last_result = json.dumps({
            "job_title":   self.job_title,
            "freelancer":  str(self.freelancer),
            "client":      str(self.client),
            "verdict":     self.ai_verdict,
            "reason":      self.ai_reasoning,
            "status":      self.status,
            "payment":     str(self.payment_amount),
        })

    # ─────────────────────────────────────────────────────────────────────────
    # Read Methods
    # ─────────────────────────────────────────────────────────────────────────

    @gl.public.view
    def get_status(self) -> str:
        return self.status

    @gl.public.view
    def get_verdict(self) -> str:
        return self.ai_verdict

    @gl.public.view
    def get_full_result(self) -> str:
        return self.last_result

    @gl.public.view
    def get_job_info(self) -> str:
        return json.dumps({
            "job_title":          self.job_title,
            "job_description":    self.job_description,
            "acceptance_criteria": self.acceptance_criteria,
            "status":             self.status,
            "payment_amount":     str(self.payment_amount),
            "client":             str(self.client),
            "freelancer":         str(self.freelancer),
        })
