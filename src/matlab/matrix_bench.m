function matrix_bench(sizes, reps)
% MATRIX_BENCH  MatrixBench for MATLAB (also runs on GNU Octave).
%   matrix_bench                      -> sizes 1000:1000:5000, 5 reps
%   matrix_bench([1000 2000], 3)
%
% Two variants:
%   loops       nested for-loops on a PRE-ALLOCATED matrix (zeros)
%   vectorized  implicit expansion: (0:n-1)' + (0:n-1)
% Loops run column-major (j outer, i inner) because MATLAB stores by column.

    if nargin < 1, sizes = 1000:1000:5000; end
    if nargin < 2, reps = 5; end

    lang = 'MATLAB';
    if exist('OCTAVE_VERSION', 'builtin') ~= 0, lang = 'Octave'; end

    variants = {'loops', @fill_loops; 'vectorized', @fill_vectorized};

    for v = 1:size(variants, 1)
        name = variants{v, 1};
        fill = variants{v, 2};
        w = fill(300); clear w;                     % warm-up (untimed)
        for n = sizes
            for r = 1:reps
                tic;
                m = fill(n);
                t = toc;
                s = sum(m(:));
                fprintf('RESULT,%s,%s,%d,%d,%.9f,%.0f\n', lang, name, n, r, t, s);
                clear m;
            end
        end
    end
end

function m = fill_loops(n)
    m = zeros(n, n);
    for j = 1:n
        for i = 1:n
            m(i, j) = i + j - 2;                    % 0-based i + j
        end
    end
end

function m = fill_vectorized(n)
    m = (0:n-1)' + (0:n-1);
end
