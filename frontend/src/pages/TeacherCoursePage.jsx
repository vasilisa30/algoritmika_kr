import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchTeacherCourseDetail } from "../api/client";
import { useAuth } from "../context/AuthContext";
import AssignmentCard from "../components/AssignmentCard";
import { LessonFileUpload } from "../components/LessonMaterials";

export default function TeacherCoursePage() {
  const { courseId } = useParams();
  const { token } = useAuth();
  const [course, setCourse] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchTeacherCourseDetail(token, courseId);
        setCourse(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, courseId]);

  function handleFileUploaded(lessonId, result) {
    setCourse((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        modules: prev.modules.map((module) => ({
          ...module,
          lessons: module.lessons.map((lesson) =>
            lesson.id === lessonId
              ? {
                  ...lesson,
                  files: result.files,
                  file_url: result.file_url,
                }
              : lesson
          ),
        })),
      };
    });
  }

  if (loading) {
    return <p className="loading">Загрузка курса...</p>;
  }

  if (error) {
    return <p className="error-box">{error}</p>;
  }

  if (!course) {
    return null;
  }

  return (
    <>
      <Link to="/teacher" className="back-link">
        ← К группам
      </Link>

      <section className="card page-section">
        <h2 className="page-title">{course.title}</h2>
        {course.description ? <p className="muted">{course.description}</p> : null}
      </section>

      {course.modules.map((module) => (
        <section key={module.id} className="card page-section">
          <h2>{module.title}</h2>
          {module.goal ? <p className="muted">{module.goal}</p> : null}
          {module.lessons.map((lesson) => (
            <article key={lesson.id} className="lesson-item">
              <h3 className="lesson-item__title">{lesson.title}</h3>
              {lesson.description ? <p>{lesson.description}</p> : null}
              <LessonFileUpload
                lessonId={lesson.id}
                token={token}
                files={lesson.files}
                fileUrl={lesson.file_url}
                onUploaded={(result) => handleFileUploaded(lesson.id, result)}
              />
              {lesson.assignments?.length > 0 ? (
                <section className="assignments-list">
                  {lesson.assignments.map((assignment) => (
                    <AssignmentCard
                      key={assignment.id}
                      assignment={assignment}
                      showStatus={false}
                      showTeacherComment={false}
                    />
                  ))}
                </section>
              ) : null}
            </article>
          ))}
        </section>
      ))}
    </>
  );
}
