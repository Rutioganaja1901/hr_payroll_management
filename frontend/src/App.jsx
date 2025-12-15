// App.jsx (Revised)
function App(){
  const token = localStorage.getItem("token");
  // Use optional chaining or a fallback to prevent "cannot read property role of null" errors
  const user = localStorage.getItem("user") ? JSON.parse(localStorage.getItem("user")) : null;

  // 1. If not logged in, force Login page
  if(!token || !user){
    return (
      <Routes>
        <Route path="/*" element={<Login />} />
      </Routes>
    );
  }

  // 2. If logged in, allow dashboards
  return (
    <Routes>
      <Route path="/" element={<Navigate to={`/${user.role}`} replace />} />
      <Route path="/admin" element={<AdminDashboard />} />
      <Route path="/manager" element={<ManagerDashboard />} />
      <Route path="/employee" element={<EmployeeDashboard />} />
      <Route path="*" element={<div>Not Found</div>} />
    </Routes>
  );
}