import TodoHeader from "./components/TodoHeader";
import TodoFormInput from "./components/TodoFormInput";
import TodoList from "./components/TodoList";
import { themeConfig } from "./contexts/theme";
import { ThemeContext } from "./contexts/ThemeContext";
import { useContext } from "react";

function App() {
  const { theme } = useContext(ThemeContext);

  return (
    <main className={`${theme.layout.bg} h-screen`}>
      <div className="bg-[url('/images/bg-desktop-dark.jpg')] h-80 bg-cover bg-center">
        <div className="max-w-175 m-auto p-8">
          <TodoHeader />

          <TodoFormInput />
          
          <TodoList />
        </div>
      </div>
    </main>
  );
}

export default App;
