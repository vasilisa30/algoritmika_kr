import { useRef, useState } from "react";
import { uploadLessonFile } from "../api/client";
import FormNotice from "./FormNotice";

function hasLessonMaterials(files, fileUrl) {
  return Boolean(files || fileUrl);
}

function fileLabel(files, fileUrl) {
  const path = files || fileUrl || "";
  const parts = path.split("/");
  return parts[parts.length - 1] || "Скачать материал";
}

function LessonMaterialsEmpty() {
  return <p className="lesson-materials lesson-materials--empty muted">Материалов пока нет</p>;
}

function LessonMaterialsDownload({ files, fileUrl }) {
  return (
    <div className="lesson-materials">
      <span className="lesson-materials__label muted">Материалы</span>
      <a
        href={fileUrl}
        target="_blank"
        rel="noreferrer"
        download
        className="lesson-materials-plaque"
      >
        {fileLabel(files, fileUrl)}
      </a>
    </div>
  );
}

export function LessonMaterialsLink({ files, fileUrl }) {
  if (!hasLessonMaterials(files, fileUrl)) {
    return <LessonMaterialsEmpty />;
  }
  return <LessonMaterialsDownload files={files} fileUrl={fileUrl} />;
}

export function LessonFileUpload({ lessonId, token, files, fileUrl, onUploaded }) {
  const inputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [notice, setNotice] = useState("");
  const [noticeType, setNoticeType] = useState("success");

  async function handleChange(event) {
    const file = event.target.files?.[0];
    if (!file) return;

    setUploading(true);
    setNotice("");
    try {
      const result = await uploadLessonFile(token, lessonId, file);
      onUploaded?.(result);
      setNoticeType("success");
      setNotice(`Файл «${file.name}» загружен`);
    } catch (err) {
      setNoticeType("error");
      setNotice(err.message);
    } finally {
      setUploading(false);
      event.target.value = "";
    }
  }

  if (!hasLessonMaterials(files, fileUrl)) {
    return (
      <div className="lesson-upload">
        <LessonMaterialsEmpty />
        <input ref={inputRef} type="file" hidden disabled={uploading} onChange={handleChange} />
        <button
          type="button"
          className="lesson-materials-upload-link"
          disabled={uploading}
          onClick={() => inputRef.current?.click()}
        >
          {uploading ? "Загрузка..." : "Загрузить"}
        </button>
        {notice ? <FormNotice message={notice} type={noticeType} /> : null}
      </div>
    );
  }

  return (
    <div className="lesson-upload">
      <LessonMaterialsDownload files={files} fileUrl={fileUrl} />
      <input ref={inputRef} type="file" hidden disabled={uploading} onChange={handleChange} />
      <button
        type="button"
        className="lesson-materials-upload-link"
        disabled={uploading}
        onClick={() => inputRef.current?.click()}
      >
        {uploading ? "Загрузка..." : "Заменить материал"}
      </button>
      <FormNotice message={notice} type={noticeType} />
    </div>
  );
}
