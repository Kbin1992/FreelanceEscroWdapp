let wallet = null;

document.getElementById("connectBtn").addEventListener("click", async () => {
  if (window.ethereum) {
    const accounts = await window.ethereum.request({
      method: "eth_requestAccounts"
    });
    wallet = accounts[0];
    alert("Connected: " + wallet);
  } else {
    alert("MetaMask not found");
  }
});

function createJob() {
  const title = document.getElementById("jobTitle").value;
  const desc = document.getElementById("jobDesc").value;
  const criteria = document.getElementById("criteria").value;

  console.log("Create Job:", title, desc, criteria);

  alert("Escrow creation function ready for GenLayer integration.");
}

function acceptJob() {
  const jobId = document.getElementById("jobIdAccept").value;

  console.log("Accept Job:", jobId);

  alert("Accept job function ready.");
}

function submitWork() {
  const jobId = document.getElementById("jobIdSubmit").value;
  const proof = document.getElementById("proof").value;

  console.log("Submit Work:", jobId, proof);

  alert("Submit work function ready.");
}
