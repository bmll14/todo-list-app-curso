import TodoHeader from "./components/TodoHeader";
import TodoFormInput from "./components/TodoFormInput";
import TodoList from "./components/TodoList";
import TodoContainer from "./components/TodoContainer/TodoContainer";

function App() {

  return (
      <TodoContainer>
        <TodoHeader />
        <TodoFormInput />
        <TodoList />
      </TodoContainer>
  );
}

export default App;