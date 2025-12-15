import React, {useEffect, useState} from "react";
import API from "../api/api";
import PayslipList from "../components/PayslipList";

export default function AdminDashboard(){
  const [employees, setEmployees] = useState([]);

  useEffect(()=>{
    API.get("/employees/").then(r=>setEmployees(r.data)).catch(console.error);
  },[]);

  return (
    <div style={{padding:20}}>
      <h2>Admin Dashboard</h2>
      <h3>Employees</h3>
      <table border="1">
        <thead><tr><th>Name</th><th>Email</th><th>Role</th><th>Salary</th></tr></thead>
        <tbody>
          {employees.map(e=>(
            <tr key={e.id}>
              <td>{e.name}</td><td>{e.email}</td><td>{e.role}</td><td>{e.salary}</td>
            </tr>
          ))}
        </tbody>
      </table>

      <h3>Generate Payroll</h3>
      <PayslipList employees={employees} />
    </div>
  );
}
