import { useCallback, useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchCourseDetail } from "../api/client";
import { useAuth } from "../context/AuthContext";
import ProgressBar from "../components/ProgressBar";
import AssignmentCard from "../components/AssignmentCard";
import AssignmentSubmissionEditor from "../components/AssignmentSubmissionEditor";
import { LessonMaterialsLink } from "../components/LessonMaterials";

export default function CoursePage() {
  const { courseId } = useParams();
  const { token } = useAuth();
  const [course, setCourse] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const handleSubmissionSaved = useCallback((assignmentId, submission) => {
    setCourse((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        modules: prev.modules.map((module) => ({
          ...module,
          lessons: module.lessons.map((lesson) => ({
            ...lesson,
            assignments: lesson.assignments?.map((assignment) =>
              assignment.id === assignmentId
                ? { ...assignment, submission }
                : assignment
            ),
          })),
        })),
      };
    });
  }, []);

  useEffect(() => {
    async function load() {
      try {
        const data = await fetchCourseDetail(token, courseId);
        setCourse(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [token, courseId]);

  if (loading) {
    return <p className="loading">Загрузка курса...</p>;
  }

  if (error) {
    return <p className="error-box">{error}</p>;
  }

  if (!course) {
    return <p className="empty-state">Курс не найден</p>;
  }

  return (
    <>
      <Link to="/" className="back-link">
        ← Назад в кабинет
      </Link>

      <section className="card page-section">
        <h2 className="page-title">{course.title}</h2>
        {course.description ? <p className="muted">{course.description}</p> : null}
        <ProgressBar value={course.progress_percent} />
      </section>

      {course.modules.map((module) => (
        <section key={module.id} className="card module-block page-section">
          <h2>{module.title}</h2>
          {module.goal ? <p className="muted">{module.goal}</p> : null}

          {module.lessons.length === 0 ? (
            <p className="empty-state">Уроки пока не добавлены</p>
          ) : (
            module.lessons.map((lesson) => (
              <article key={lesson.id} className="lesson-item">
                <h3 className="lesson-item__title">{lesson.title}</h3>
                {lesson.description ? <p>{lesson.description}</p> : null}
                <LessonMaterialsLink files={lesson.files} fileUrl={lesson.file_url} />

                {lesson.assignments?.length > 0 ? (
                  <section className="assignments-list">
                    {lesson.assignments.map((assignment) => (
                      <AssignmentCard key={assignment.id} assignment={assignment}>
                        <AssignmentSubmissionEditor
                          assignmentId={assignment.id}
                          token={token}
                          initialSubmission={assignment.submission}
                          onSaved={(submission) =>
                            handleSubmissionSaved(assignment.id, submission)
                          }
                        />
                      </AssignmentCard>
                    ))}
                  </section>
                ) : null}
              </article>
            ))
          )}
        </section>
      ))}
    </>
  );
}
