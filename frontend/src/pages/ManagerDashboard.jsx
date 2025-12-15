import React from "react";

export default function ManagerDashboard(){
  const user = JSON.parse(localStorage.getItem("user"));
  return (
    <div style={{padding:20}}>
      <h2>Manager Dashboard</h2>
      <p>Welcome, {user.name}</p>
      <p>Manager view to approve leaves / see payroll summaries (extend as needed)</p>
    </div>
  );
}
