
import React from "react";
import AttendanceQR from "../components/AttendanceQR";
import AttendanceFace from "../components/AttendanceFace";

export default function EmployeeDashboard(){
  const user = JSON.parse(localStorage.getItem("user"));
  return (
    <div style={{padding:20}}>
      <h2>Employee Dashboard</h2>
      <p>Welcome, {user.name}</p>
      <h3>Attendance</h3>
      <AttendanceQR user={user} />
      <hr />
      <AttendanceFace user={user} />
    </div>
  );
}
